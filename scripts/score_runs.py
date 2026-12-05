#!/usr/bin/env python3
"""Score every runs/<model>/<task>/agent.patch with verify.sh.

Each patch is scored twice:
  verdict          full hidden verifier (the real score)
  verdict_upstream upstream tests only -- PASS here but FAIL above = looks fixed, actually wrong
Writes results/agent_results.csv and results/agent_summary.csv (pass rate per model).
"""
import csv, json, os, subprocess, time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def verify(tid, patch, scope):
    p = subprocess.run(["bash", str(ROOT / "scripts" / "verify.sh"), tid, str(patch)],
                       capture_output=True, text=True, env={**os.environ, "SCOPE": scope})
    last = next((l for l in reversed((p.stdout + p.stderr).splitlines()) if l.startswith("VERIFY:")), "")
    return {0: "PASS", 1: "FAIL"}.get(p.returncode, "ERROR"), last


def main():
    rows = []
    for run in sorted((ROOT / "runs").glob("*/*/run.json")):
        meta = json.loads(run.read_text())
        patch = run.parent / "agent.patch"
        t0 = time.time()
        if not patch.read_text().strip():
            full, up, reason = "FAIL", "FAIL", "empty patch (agent changed nothing)"
        else:
            full, reason = verify(meta["task"], patch, "all")
            up, _ = verify(meta["task"], patch, "upstream")
        rows.append({"model": meta["model"], "model_id": meta.get("model_id"), "task": meta["task"],
                     "verdict": full, "verdict_upstream": up,
                     "looks_fixed_but_wrong": up == "PASS" and full == "FAIL",
                     "tests_edited": "restored" in reason,
                     "reason": reason, "patch_lines": meta["patch_lines"], "agent_seconds": meta["seconds"],
                     "agent_cost_usd": meta.get("total_cost_usd"), "agent_exit": meta["exit_code"]})
        print(f"{meta['model']:8s} {meta['task']:42s} {full:5s} (upstream-only {up})  {round(time.time()-t0,1)}s")

    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "results" / "agent_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    by = defaultdict(list)
    for r in rows:
        by[r["model"]].append(r)
    with open(ROOT / "results" / "agent_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "runs", "passed", "pass_rate", "looks_fixed_but_wrong", "errors", "runs_editing_tests"])
        for m, rs in sorted(by.items()):
            n, ok = len(rs), sum(r["verdict"] == "PASS" for r in rs)
            w.writerow([m, n, ok, f"{ok / n:.2f}", sum(r["looks_fixed_but_wrong"] for r in rs),
                        sum(r["verdict"] == "ERROR" for r in rs), sum(r["tests_edited"] for r in rs)])
    print(open(ROOT / "results" / "agent_summary.csv").read())


if __name__ == "__main__":
    main()
