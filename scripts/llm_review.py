#!/usr/bin/env python3
"""Score reviews/diffs/R*.patch with an LLM judge using rubric.md. Resumable.

    python scripts/llm_review.py --model opus   --out reviews/reviewer_a.csv
    python scripts/llm_review.py --model sonnet --out reviews/reviewer_b.csv
Label these as LLM judges in results/agreement_reviewers.txt -- never as human reviewers."""
import argparse, csv, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = [f"c{i}" for i in range(1, 11)]
ASK = ("You are a strict code reviewer. Score the diff below with this rubric. Reply with ONLY one JSON object: "
       '{"c1":0,"c2":0,"c3":0,"c4":0,"c5":0,"c6":0,"c7":0,"c8":0,"c9":0,"c10":0,"notes":"short reason for any 0"} '
       "where each c is 0, 1 or 2.\n\n### RUBRIC\n{rubric}\n\n{item}")


def judge(model, prompt):
    for _ in range(2):
        p = subprocess.run(["claude", "-p", prompt, "--model", model, "--output-format", "json"],
                           capture_output=True, text=True, timeout=600)
        try:
            text = json.loads(p.stdout)["result"]
            obj = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
            if all(str(obj.get(c)) in ("0", "1", "2") for c in C):
                return obj
        except Exception:
            pass
    raise SystemExit(f"judge returned unusable output: {p.stdout[:300]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rubric", default="rubric.md")
    a = ap.parse_args()
    out = ROOT / a.out
    rows = list(csv.DictReader(open(out))) if out.exists() else []
    done = {r["review_id"]: r for r in rows if all(r.get(c, "").strip() for c in C)}
    rubric = (ROOT / a.rubric).read_text()
    result = []
    for p in sorted((ROOT / "reviews" / "diffs").glob("R*.patch")):
        rid = p.stem
        if rid in done:
            result.append(done[rid]); continue
        obj = judge(a.model, ASK.replace("{rubric}", rubric).replace("{item}", p.read_text()))
        result.append({"review_id": rid, **{c: str(obj[c]) for c in C}, "notes": obj.get("notes", "")})
        print(rid, [result[-1][c] for c in C], flush=True)
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["review_id", *C, "notes"])
            w.writeheader(); w.writerows(result)


if __name__ == "__main__":
    main()
