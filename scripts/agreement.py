#!/usr/bin/env python3
"""Inter-reviewer agreement per rubric criterion: exact agreement % and Cohen's kappa.

    python scripts/agreement.py reviews/reviewer_a.csv reviews/reviewer_b.csv results/agreement_before.csv
    (after calibration, score again into new sheets and write results/agreement_after.csv)
"""
import csv, sys
from collections import Counter

C = [f"c{i}" for i in range(1, 11)]


def load(p):
    rows = {r["review_id"]: r for r in csv.DictReader(open(p))}
    for rid, r in rows.items():
        for c in C:
            if r[c].strip() not in ("0", "1", "2"):
                sys.exit(f"{p}: {rid} {c} is {r[c]!r}, must be 0/1/2")
    return rows


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[k] * cy[k] for k in ("0", "1", "2")) / (n * n)
    return po, (None if pe == 1 else (po - pe) / (1 - pe))


a, b = load(sys.argv[1]), load(sys.argv[2])
ids = sorted(set(a) & set(b))
if not ids:
    sys.exit("no shared review_ids")
out = []
allx, ally = [], []
for c in C:
    x, y = [a[i][c].strip() for i in ids], [b[i][c].strip() for i in ids]
    allx += x; ally += y
    po, k = kappa(x, y)
    out.append([c, len(ids), f"{po:.2f}", "NA" if k is None else f"{k:.2f}"])
po, k = kappa(allx, ally)
out.append(["overall", len(ids) * len(C), f"{po:.2f}", "NA" if k is None else f"{k:.2f}"])
with open(sys.argv[3], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["criterion", "n", "exact_agreement", "cohens_kappa"])
    w.writerows(out)
for row in out:
    print(*row, sep="\t")
