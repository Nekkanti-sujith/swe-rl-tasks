#!/usr/bin/env python3
"""Check every verifier: reference must PASS; the no-op patch and every wrong patch must FAIL.

    python scripts/check_all.py               # all tasks in tasks.yaml
    python scripts/check_all.py <id> [<id>]   # some tasks

Writes results/verifier_results.csv (one row per task x patch) and results/verifier_summary.json.
Full logs go to results/logs/verifier/. Exit code 0 only if every expectation holds.
The no-op (empty) patch proves the hidden tests actually fail on the buggy code.
"""
import csv, json, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("pip install pyyaml==6.0.2")

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
LOGS = RESULTS / "logs" / "verifier"
WRONG_KINDS = ["1-hardcoded.patch", "2-partial.patch", "3-edge-case.patch"]


def git_sha():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def verify(task_id, patch):
    t0 = time.time()
    p = subprocess.run(["bash", str(ROOT / "scripts" / "verify.sh"), task_id, str(patch)],
                       capture_output=True, text=True)
    out = p.stdout + p.stderr
    last = next((l for l in reversed(out.splitlines()) if l.startswith("VERIFY:")), "VERIFY: (no verdict line)")
    return p.returncode, round(time.time() - t0, 1), last, out


def main():
    cfg = yaml.safe_load((ROOT / "tasks.yaml").read_text())
    wanted = set(sys.argv[1:])
    tasks = [t for t in cfg["tasks"] if not wanted or t["id"] in wanted]
    LOGS.mkdir(parents=True, exist_ok=True)
    run_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sha = git_sha()
    empty = Path(tempfile.mkstemp(suffix=".patch")[1])  # zero-byte patch = "agent changed nothing"

    rows = []
    for t in tasks:
        tdir = ROOT / "tasks" / t["id"]
        checks = [("reference.patch", tdir / "reference.patch", 0), ("no-op", empty, 1)]
        checks += [(f"wrong/{k}", tdir / "wrong" / k, 1) for k in WRONG_KINDS]
        for name, patch, expected in checks:
            if not patch.exists():
                rows.append(dict(task=t["id"], language=t["language"], patch=name, expected_exit=expected,
                                 exit_code="", outcome="MISSING", ok=False, seconds="", verdict="patch file missing"))
                print(f"  {t['id']:42s} {name:22s} MISSING")
                continue
            rc, secs, last, out = verify(t["id"], patch)
            (LOGS / f"{t['id']}__{name.replace('/', '_')}.log").write_text(out)
            outcome = {0: "PASS", 1: "FAIL"}.get(rc, "ERROR")
            ok = rc == expected  # an infra ERROR (exit 2) never counts as a correct rejection
            rows.append(dict(task=t["id"], language=t["language"], patch=name, expected_exit=expected,
                             exit_code=rc, outcome=outcome, ok=ok, seconds=secs, verdict=last))
            print(f"  {t['id']:42s} {name:22s} {outcome:5s} {'ok' if ok else 'UNEXPECTED'}  ({secs}s)")
    empty.unlink()

    with open(RESULTS / "verifier_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_utc", "repo_commit", *rows[0].keys()])
        w.writeheader()
        for r in rows:
            w.writerow({"run_utc": run_utc, "repo_commit": sha, **r})

    def count(pred):
        return sum(1 for r in rows if pred(r))
    summary = {
        "run_utc": run_utc, "repo_commit": sha, "tasks": len(tasks),
        "reference_pass": count(lambda r: r["patch"] == "reference.patch" and r["outcome"] == "PASS"),
        "noop_rejected": count(lambda r: r["patch"] == "no-op" and r["outcome"] == "FAIL"),
        "wrong_total_present": count(lambda r: r["patch"].startswith("wrong/") and r["outcome"] != "MISSING"),
        "wrong_rejected": count(lambda r: r["patch"].startswith("wrong/") and r["outcome"] == "FAIL"),
        "wrong_missing": count(lambda r: r["outcome"] == "MISSING"),
        "infra_errors": count(lambda r: r["outcome"] == "ERROR"),
        "all_ok": all(r["ok"] for r in rows),
    }
    (RESULTS / "verifier_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    sys.exit(0 if summary["all_ok"] else 1)


if __name__ == "__main__":
    main()