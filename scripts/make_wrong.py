#!/usr/bin/env python3
"""Author wrong patches by editing a scratch copy of a task's buggy repo.

    python scripts/make_wrong.py start <task-id>          # fresh copy in .scratch/<task-id>/
    #   ... edit source files in .scratch/<task-id>/ ...
    python scripts/make_wrong.py save  <task-id> <kind>   # kind: 1-hardcoded | 2-partial | 3-edge-case
    python scripts/make_wrong.py show  <task-id>          # print the current diff

`save` writes tasks/<id>/wrong/<kind>.patch and resets the scratch copy for the next one.
It refuses diffs that touch test or test-config files: a wrong patch must be rejected because
the hidden tests catch the bad logic, not because the tamper check fired.
"""
import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = ("1-hardcoded", "2-partial", "3-edge-case")
TEST_OR_CONFIG = re.compile(
    r"(^|/)(tests?|src/test)/|(^|/)test_[^/]*\.py$|_test\.py$|Test[^/]*\.java$|"
    r"(^|/)(conftest\.py|pytest\.ini|tox\.ini|setup\.cfg|pyproject\.toml|pom\.xml|noxfile\.py|"
    r"sitecustomize\.py|usercustomize\.py|[^/]*\.pth)$")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def scratch_dir(tid):
    if not (ROOT / "tasks" / tid / "repo" / ".git").exists():
        sys.exit(f"tasks/{tid}/repo missing: run python scripts/new_task.py {tid}")
    return ROOT / ".scratch" / tid


def start(tid):
    dst = scratch_dir(tid)
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "tasks" / tid / "repo", dst, symlinks=True)
    print(f"edit files in {dst.relative_to(ROOT)}/ then run: python scripts/make_wrong.py save {tid} <kind>")


def current_diff(dst):
    git(dst, "add", "-A")
    return git(dst, "diff", "--cached", "--no-renames")


def save(tid, kind):
    if kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    dst = scratch_dir(tid)
    if not dst.exists():
        sys.exit(f"no scratch copy: run python scripts/make_wrong.py start {tid}")
    diff = current_diff(dst)
    if not diff.strip():
        sys.exit("no changes in the scratch copy")
    touched = git(dst, "diff", "--cached", "--name-only", "--no-renames").split()
    bad = [p for p in touched if TEST_OR_CONFIG.search(p)]
    if bad:
        git(dst, "reset", "-q")
        sys.exit(f"refusing: wrong patches must only change source files, not {bad}")
    out = ROOT / "tasks" / tid / "wrong" / f"{kind}.patch"
    out.parent.mkdir(exist_ok=True)
    out.write_text(diff)
    git(dst, "reset", "-q", "--hard")
    git(dst, "clean", "-fdq")
    print(f"wrote {out.relative_to(ROOT)} ({len(diff.splitlines())} lines); scratch copy reset")


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("start", "save", "show"):
        sys.exit(__doc__)
    cmd, tid = sys.argv[1], sys.argv[2]
    if cmd == "start":
        start(tid)
    elif cmd == "show":
        print(current_diff(scratch_dir(tid)))
    else:
        if len(sys.argv) != 4:
            sys.exit("usage: make_wrong.py save <task-id> <kind>")
        save(tid, sys.argv[3])


if __name__ == "__main__":
    main()