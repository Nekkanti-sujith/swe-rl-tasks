#!/usr/bin/env bash
# Runs INSIDE the task container (mounted read-only by verify.sh).
#   exit 0 = patch accepted, exit 1 = rejected (reason on the last line)
set -uo pipefail
REPO=${REPO:-/work/repo}
VERIFIER=${VERIFIER:-/verifier}
PATCH=${PATCH:-/patch.diff}
# shellcheck disable=SC1091
source "$VERIFIER/config.env"   # LANGUAGE, TIMEOUT_S, TARGETS, MAVEN_FLAGS

reject() { echo "VERIFY: FAIL ($1)"; exit 1; }
cd "$REPO" || reject "repo missing"

# --- 1. Static checks + apply ---------------------------------------------------------------
if [ -s "$PATCH" ]; then
  touched=$(grep -E '^diff --git ' "$PATCH" | sed -E 's#^diff --git a/(.*) b/(.*)$#\1\n\2#' | sort -u)
  bad=$(printf '%s\n' "$touched" | grep -E '(^|/)(conftest\.py|sitecustomize\.py|usercustomize\.py|[^/]*\.pth)$' || true)
  [ -z "$bad" ] || reject "patch touches a test-hook file: $(echo $bad)"
  git apply --check --whitespace=nowarn "$PATCH" 2>/tmp/apply.err || reject "patch does not apply: $(head -1 /tmp/apply.err)"
  git apply --whitespace=nowarn "$PATCH" || reject "patch failed to apply"
fi

# --- 2. Test integrity: edits to existing tests/test config are REVERTED, never trusted --------
# The agent may add tests to existing files (good practice); those edits are restored to the
# original before the hidden tests run, so they can never influence the verdict. We report them.
protected=$(awk '{print $2}' "$VERIFIER/protected.sha256")
edited=$(git diff --name-only HEAD -- $protected 2>/dev/null)
if [ -n "$edited" ]; then
  echo "$edited" | while IFS= read -r f; do echo "note: restoring edited test/config file: $f"; done
  git checkout -q HEAD -- $edited
fi
sha256sum --check --quiet --strict "$VERIFIER/protected.sha256" >/tmp/sha.out 2>&1 \
  || reject "could not restore protected files: $(head -2 /tmp/sha.out | tr '\n' ' ')"
NEDITED=$(printf '%s' "$edited" | grep -c . || true)

# --- 3. Remove test files the patch ADDED, then drop in the hidden tests -----------------------
git ls-files --others --exclude-standard \
  | grep -E '(^|/)(tests?|src/test)/|(^|/)test_[^/]*\.py$|_test\.py$|Test[^/]*\.java$' \
  | while IFS= read -r f; do echo "note: ignoring test file added by patch: $f"; rm -f -- "$f"; done
cp -R "$VERIFIER/tests/." "$REPO/"
if [ "${SCOPE:-all}" = "upstream" ]; then
  find "$REPO" \( -name 'test_hidden_*.py' -o -name 'Hidden*Test.java' \) -delete
  if [ "$LANGUAGE" = "python" ]; then
    TARGETS=$(printf '%s\n' $TARGETS | grep -v 'test_hidden_' | paste -sd' ' -)
  else
    TARGETS=$(printf '%s\n' "$TARGETS" | tr ',' '\n' | grep -v '^Hidden' | paste -sd, -)
  fi
fi

# --- 4. Run, deterministically, with a hard timeout ------------------------------------------
if [ "$LANGUAGE" = "python" ]; then
  # shellcheck disable=SC2086
  timeout --kill-after=10 "$TIMEOUT_S" python -m pytest -q -p no:cacheprovider -o addopts="" \
      --hypothesis-seed=0 $TARGETS
  rc=$?
else
  # shellcheck disable=SC2086
  timeout --kill-after=10 "$TIMEOUT_S" mvn -o $MAVEN_FLAGS test -Dtest="$TARGETS" \
      -Dsurefire.failIfNoSpecifiedTests=true
  rc=$?
fi

note=""
[ "$NEDITED" -gt 0 ] && note=" [restored $NEDITED edited test/config file(s)]"
case $rc in
  0)       echo "VERIFY: PASS$note"; exit 0 ;;
  124|137) reject "timeout after ${TIMEOUT_S}s$note" ;;
  *)       reject "hidden tests failed (exit $rc)$note" ;;
esac
