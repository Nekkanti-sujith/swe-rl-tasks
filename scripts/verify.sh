#!/usr/bin/env bash
# usage: scripts/verify.sh <task-id> <patch-file>
#        SCOPE=upstream scripts/verify.sh ...   (diagnostic: run only the upstream fix's tests)
#   exit 0 = accepted, 1 = rejected, 2 = infrastructure error (Docker/build problem, NOT a verdict)
# Builds tasks/<id>/Dockerfile (cached), then runs the hidden tests in a fresh container with
# no network. The verifier directory is mounted read-only at run time and never baked into the image.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -eq 2 ] || { echo "usage: $0 <task-id> <patch-file>"; exit 2; }
TASK=$1
PATCH=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
TDIR=$ROOT/tasks/$TASK

[ -f "$PATCH" ] || { echo "patch not found: $2"; exit 2; }
[ -d "$TDIR/repo" ] || { echo "tasks/$TASK/repo missing: run python scripts/new_task.py $TASK"; exit 2; }

IMAGE="swe-rl-tasks/$TASK:latest"
if ! docker build -q -t "$IMAGE" "$TDIR" >/tmp/build-"$TASK".log 2>&1; then
  echo "VERIFY: ERROR (docker build failed, see /tmp/build-$TASK.log)"; exit 2
fi

set +e
docker run --rm --network none --cpus 2 --memory 4g -e SCOPE="${SCOPE:-all}" \
  -v "$TDIR/verifier:/verifier:ro" \
  -v "$PATCH:/patch.diff:ro" \
  -v "$ROOT/scripts/harness.sh:/harness.sh:ro" \
  "$IMAGE" bash /harness.sh
rc=$?
set -e

case $rc in
  0|1) exit $rc ;;
  *)   echo "VERIFY: ERROR (container exit $rc)"; exit 2 ;;
esac