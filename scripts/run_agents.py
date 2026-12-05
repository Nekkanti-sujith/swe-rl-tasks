#!/usr/bin/env python3
"""Run Claude Code headless on every task x model. Saves diff + transcript per run.

    python scripts/run_agents.py --models opus,sonnet,haiku               # all 20 tasks
    python scripts/run_agents.py --models sonnet --tasks py-toolz-interpose-empty
    python scripts/run_agents.py --models sonnet --force                  # redo finished runs

Output: runs/<model>/<task>/{agent.patch, transcript.jsonl, run.json}
Each run works in a fresh copy of tasks/<id>/repo; the agent never sees verifier/ or wrong/.
Finished runs are skipped, so you can stop and resume.
"""
import argparse, json, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROMPT = "Fix the following issue in the repository in the current directory.\n\n{task}"
TOOLS = "Read,Edit,Write,Glob,Grep,Bash"
# build/cache output the agent may create; never part of its patch
EXCLUDE = ["__pycache__", ".pytest_cache", ".hypothesis", "*.egg-info", "target", ".mypy_cache", "*.pyc"]


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def run_one(model, tid, timeout):
    out = ROOT / "runs" / model / tid
    work = out / "work"
    if work.exists():
        shutil.rmtree(work)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "tasks" / tid / "repo", work, symlinks=True)
    (work / ".git" / "info").mkdir(exist_ok=True)
    (work / ".git" / "info" / "exclude").write_text("\n".join(EXCLUDE) + "\n")

    prompt = PROMPT.format(task=(ROOT / "tasks" / tid / "task.md").read_text())
    cmd = ["claude", "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits", "--allowedTools", TOOLS]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=timeout)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, stdout, stderr = "timeout", (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), ""
    secs = round(time.time() - t0, 1)
    (out / "transcript.jsonl").write_text(stdout)
    if stderr:
        (out / "stderr.txt").write_text(stderr)

    git(work, "add", "-A")
    patch = git(work, "diff", "--cached", "--no-renames")
    (out / "agent.patch").write_text(patch)

    result = {}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            result["model_id"] = ev.get("model")
        if ev.get("type") == "result":
            result.update({k: ev.get(k) for k in ("num_turns", "total_cost_usd", "is_error", "duration_ms")})
    meta = {"model": model, "task": tid, "exit_code": rc, "seconds": secs,
            "patch_lines": len(patch.splitlines()), "finished_utc": datetime.now(timezone.utc).isoformat(), **result}
    (out / "run.json").write_text(json.dumps(meta, indent=2) + "\n")
    shutil.rmtree(work)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True, help="comma-separated, e.g. opus,sonnet,haiku")
    ap.add_argument("--tasks", default="", help="comma-separated task ids (default: all)")
    ap.add_argument("--timeout", type=int, default=1200, help="seconds per run (default 1200)")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if shutil.which("claude") is None:
        sys.exit("claude CLI not found on PATH")
    ids = [t["id"] for t in yaml.safe_load((ROOT / "tasks.yaml").read_text())["tasks"]]
    if a.tasks:
        ids = [t for t in a.tasks.split(",") if t]
    for model in a.models.split(","):
        for tid in ids:
            if "TBD" in (ROOT / "tasks" / tid / "task.md").read_text()[:200]:
                sys.exit(f"{tid}: task.md is still TBD -- run scripts/write_task_md.py")
            if (ROOT / "runs" / model / tid / "run.json").exists() and not a.force:
                print(f"skip  {model:8s} {tid}")
                continue
            print(f"run   {model:8s} {tid} ...", flush=True)
            m = run_one(model, tid, a.timeout)
            print(f"      exit={m['exit_code']} {m['seconds']}s patch_lines={m['patch_lines']} "
                  f"cost={m.get('total_cost_usd')}", flush=True)


if __name__ == "__main__":
    main()
