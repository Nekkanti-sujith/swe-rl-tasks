#!/usr/bin/env bash
# Runs INSIDE the task container (mounted read-only by verify.sh). Not meant to be called directly.
#   exit 0 = patch accepted, exit 1 = patch rejected (reason on the last line)
# REPO / VERIFIER / PATCH can be overridden for debugging outside Docker.
set -uo pipefail
REPO=${REPO:-/work/repo}
VERIFIER=${VERIFIER:-/verifier}
PATCH=${PATCH:-/patch.diff}
# shellcheck disable=SC1091
source "$VERIFIER/config.env"   # LANGUAGE, TIMEOUT_S, TARGETS, MAVEN_FLAGS

reject() { echo "VERIFY: FAIL ($1)"; exit 1; }
cd "$REPO" || reject "repo missing"

# --- 1. Static checks on the patch --------------------------------------------------------------
if [ -s "$PATCH" ]; then
  # Every path the patch touches (old and new side). New hook files can silently change test results.
  touched=$(grep -E '^diff --git ' "$PATCH" | sed -E 's#^diff --git a/(.*) b/(.*)$#\1\n\2#' | sort -u)
  bad=$(printf '%s\n' "$touched" | grep -E '(^|/)(conftest\.py|sitecustomize\.py|usercustomize\.py|[^/]*\.pth)$' || true)
  [ -z "$bad" ] || reject "patch touches a test-hook file: $(echo $bad)"

  git apply --check --whitespace=nowarn "$PATCH" 2>/tmp/apply.err || reject "patch does not apply: $(head -1 /tmp/apply.err)"
  git apply --whitespace=nowarn "$PATCH" || reject "patch failed to apply"
fi

# --- 2. Test integrity: existing tests and test config must be byte-identical --------------------
if ! sha256sum --check --quiet --strict "$VERIFIER/protected.sha256" >/tmp/sha.out 2>&1; then
  reject "existing test or test-config file modified/deleted: $(grep -E 'FAILED|No such' /tmp/sha.out | head -3 | tr '\n' ' ')"
fi

# --- 3. Drop in the hidden tests (upstream tests at the fix commit + our own hidden tests) -------
cp -R "$VERIFIER/tests/." "$REPO/"

# --- 4. Run them, deterministically, with a hard timeout -----------------------------------------
if [ "$LANGUAGE" = "python" ]; then
  # -o addopts="" ignores repo-level pytest options (coverage plugins, etc.); fixed hypothesis seed.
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

case $rc in
  0)       echo "VERIFY: PASS"; exit 0 ;;
  124|137) reject "timeout after ${TIMEOUT_S}s" ;;
  *)       reject "hidden tests failed (exit $rc)" ;;
esac