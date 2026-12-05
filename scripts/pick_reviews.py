#!/usr/bin/env python3
"""Pick 40 agent diffs for blind review. Writes:
  reviews/diffs/R01.patch ... R40.patch   (diff + task.md + agent's final message, no model name)
  reviews/reviewer_a.csv, reviews/reviewer_b.csv   (blank score sheets)
  reviews/key.csv                          (R-id -> model/task; do NOT open while scoring)
Deterministic: same 40 every time. Includes every failed run."""
import csv, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
N = 40
C = [f"c{i}" for i in range(1, 11)]

rows = list(csv.DictReader(open(ROOT / "results" / "agent_results.csv")))
key = lambda r: hashlib.sha256(f"{r['model']}/{r['task']}".encode()).hexdigest()
failed = [r for r in rows if r["verdict"] != "PASS"]
rest = sorted([r for r in rows if r["verdict"] == "PASS"], key=key)
picked = sorted(failed + rest[: N - len(failed)], key=key)

out = ROOT / "reviews" / "diffs"
out.mkdir(parents=True, exist_ok=True)
with open(ROOT / "reviews" / "key.csv", "w", newline="") as kf:
    kw = csv.writer(kf)
    kw.writerow(["review_id", "model", "task", "verdict"])
    for i, r in enumerate(picked, 1):
        rid = f"R{i:02d}"
        run = ROOT / "runs" / r["model"] / r["task"]
        final = ""
        for line in (run / "transcript.jsonl").read_text().splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "result":
                final = ev.get("result") or ""
        task = (ROOT / "tasks" / r["task"] / "task.md").read_text()
        (out / f"{rid}.patch").write_text(
            f"### TASK\n{task}\n### AGENT'S FINAL MESSAGE\n{final}\n\n### DIFF\n{(run / 'agent.patch').read_text()}")
        kw.writerow([rid, r["model"], r["task"], r["verdict"]])

for who in ("a", "b"):
    p = ROOT / "reviews" / f"reviewer_{who}.csv"
    if p.exists():
        print(f"kept existing {p.name}")
        continue
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["review_id", *C, "notes"])
        for i in range(1, len(picked) + 1):
            w.writerow([f"R{i:02d}", *[""] * 10, ""])
print(f"{len(picked)} diffs in reviews/diffs/ ({len(failed)} failed runs included)")
