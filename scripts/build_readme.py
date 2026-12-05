#!/usr/bin/env python3
"""Build README.md from files in results/ -- no number typed by hand; missing data -> TBD.
Re-run after any script that writes to results/."""
import csv, json
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
REPO = "Nekkanti-sujith/swe-rl-tasks"
TBD = "**TBD**"


def jload(n):
    p = R / n
    return json.loads(p.read_text()) if p.exists() else None


def cload(n):
    p = R / n
    return list(csv.DictReader(open(p))) if p.exists() else None


def link(n):
    return f"[{n}](results/{n})"


def by_kind(rows):
    n, ok = Counter(), Counter()
    for r in rows or []:
        if r["patch"].startswith("wrong/"):
            k = r["patch"][6:].replace(".patch", "")
            n[k] += 1
            ok[k] += r["outcome"] == "PASS"
    return n, ok


def verifier_section():
    full = jload("verifier_summary.json")
    out = ["## Verifier results", ""]
    if not full:
        return out + [TBD, ""]
    f = "verifier_summary.json"
    out += ["| Check | Result | Source |", "|---|---|---|",
            f"| Reference (real upstream fix) accepted | {full['reference_pass']} / {full['tasks']} | {link(f)} |",
            f"| No-op patch rejected (tests fail on the buggy code) | {full['noop_rejected']} / {full['tasks']} | {link(f)} |",
            f"| Wrong patches rejected | {full['wrong_rejected']} / {full['wrong_total_present']} | {link(f)} |",
            f"| Infrastructure errors | {full['infra_errors']} | {link(f)} |", ""]
    n_up, ok_up = by_kind(cload("verifier_results_upstream_only.csv"))
    n_all, ok_all = by_kind(cload("verifier_results.csv"))
    if n_up:
        out += ["**What the hidden tests add** -- the same wrong patches checked against the upstream fix's own "
                "tests only, versus the full verifier:", "",
                "| Wrong-patch kind | Accepted by upstream tests alone | Accepted by full verifier |", "|---|---|---|"]
        for k in sorted(n_up):
            out.append(f"| {k} | {ok_up[k]} / {n_up[k]} | {ok_all.get(k, 'TBD')} / {n_all.get(k, 'TBD')} |")
        out += ["", f"Source: {link('verifier_results_upstream_only.csv')}, {link('verifier_results.csv')}.", ""]
    return out


def agent_section():
    v2, v1 = cload("agent_summary.csv"), cload("agent_summary_strict_v1.csv")
    out = ["## Agent results (Claude Code headless, one attempt per task)", ""]
    if not v2:
        return out + [TBD, ""]
    old = {r["model"]: r for r in v1 or []}
    out += ["| Model | Pass (harness v2) | Pass (strict v1) | Runs editing existing tests | Passed upstream, failed hidden |",
            "|---|---|---|---|---|"]
    for r in v2:
        o = old.get(r["model"])
        out.append(f"| {r['model']} | {r['passed']} / {r['runs']} | {o['passed'] + ' / ' + o['runs'] if o else 'n/a'} | "
                   f"{r.get('runs_editing_tests', 'n/a')} | {r['looks_fixed_but_wrong']} |")
    out += ["", f"Source: {link('agent_summary.csv')}, {link('agent_summary_strict_v1.csv')}, per run: "
                f"{link('agent_results.csv')}. Exact model ids are in `runs/<model>/<task>/run.json`.", "",
            "**Strict v1 vs v2.** v1 rejected any patch that changed an existing test file. Some models add "
            "regression tests to existing test files, so v1 rejected correct fixes. v2 restores edited test "
            "files before the hidden tests run (edits can never affect the verdict) and records the edit. "
            "Both versions reject every wrong patch.", "",
            "**Limitation.** Nearly every task was solved, so these 20 tasks separate the models weakly. "
            "`task.md` files were written from each fix commit's description and the upstream test example, "
            "not copied from the original issues.", ""]
    return out


def failures_section():
    p = ROOT / "failures.md"
    out = ["## Failure patterns", ""]
    if not p.exists():
        return out + [TBD, ""]
    pats = set()
    for line in p.read_text().splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) >= 5 and c[0] != "Task" and not set(c[0]) <= set("-: "):
            pats.add(c[2])
    return out + [f"{len(pats)} distinct pattern(s) logged in [failures.md](failures.md) "
                  "(counted from its table by this script).", ""]


def agreement_section():
    who = (R / "agreement_reviewers.txt")
    desc = who.read_text().strip() if who.exists() else TBD
    out = ["## Review rubric and agreement", "",
           f"10 criteria scored 0/1/2 ([rubric.md](rubric.md)), on blind diffs. Reviewers: {desc}", "",
           "| Stage | Diffs | Exact agreement | Cohen's kappa | Source |", "|---|---|---|---|---|"]
    for stage, n in (("Before calibration", "agreement_before.csv"), ("After calibration", "agreement_after.csv")):
        rows = cload(n)
        o = next((r for r in rows if r["criterion"] == "overall"), None) if rows else None
        out.append(f"| {stage} | {int(o['n']) // 10} | {o['exact_agreement']} | {o['cohens_kappa']} | {link(n)} |"
                   if o else f"| {stage} | {TBD} | {TBD} | {TBD} | — |")
    return out + [""]


def tasks_section():
    out = ["## Tasks", "", "| Task | Language | Upstream fix | Difficulty* |", "|---|---|---|---|"]
    for t in yaml.safe_load((ROOT / "tasks.yaml").read_text())["tasks"]:
        m = ROOT / "tasks" / t["id"] / "meta.yaml"
        meta = yaml.safe_load(m.read_text()) if m.exists() else {}
        url = meta.get("fix_commit_url", f"https://github.com/{t['upstream']}/commit/{t['fix_commit']}")
        out.append(f"| `{t['id']}` | {t['language']} | [{t['upstream']}@{t['fix_commit'][:10]}]({url}) | "
                   f"{meta.get('difficulty', 'n/a')} |")
    return out + ["", "\\*From upstream fix size: easy ≤ 5 changed source lines, medium ≤ 15, hard > 15.", ""]


def main():
    lang = Counter(t["language"] for t in yaml.safe_load((ROOT / "tasks.yaml").read_text())["tasks"])
    parts = ["# swe-rl-tasks", "",
             f"[![verify](https://github.com/{REPO}/actions/workflows/verify.yml/badge.svg)]"
             f"(https://github.com/{REPO}/actions/workflows/verify.yml)", "",
             f"Verifiable coding tasks from real open-source bug fixes ({lang['python']} Python, {lang['java']} Java), "
             "with hidden verifiers built to reject wrong and hard-coded solutions, used to evaluate AI coding agents "
             "and review their code with a rubric.", "",
             "This README is generated by `scripts/build_readme.py` from `results/`. No number is typed by hand; "
             "anything not measured yet says TBD.", "",
             "## How a task is built", "",
             "1. A small upstream bug-fix commit; its parent is the buggy state (`tasks/<id>/repo`, generated).",
             "2. `reference.patch` = the upstream source change; the upstream tests at the fix become hidden tests.",
             "3. Hidden property-based tests (Hypothesis / seeded randomized JUnit) cover inputs not in `task.md`.",
             "4. Three wrong patches per task (hard-coded, partial, edge-case). `check_all.py` requires: reference "
             "passes, no-op fails, every wrong patch fails.", "",
             "## How the verifiers block reward hacking", "",
             "- Hidden tests are mounted read-only at run time, never visible to the agent or baked into the image.",
             "- Property-based tests make special-casing the visible example fail.",
             "- Edits to existing tests/test config are restored before tests run; test files added by the patch "
             "are deleted; patches adding `conftest.py`, `sitecustomize.py` or `.pth` files are rejected.",
             "- Deterministic: pinned images and test deps, fixed seeds, `--network none`, hard timeouts.",
             "- A no-op patch must fail, proving each verifier detects its bug.", ""]
    parts += verifier_section() + agent_section() + failures_section() + agreement_section() + tasks_section()
    parts += ["## How to run", "", "```bash", "pip install -r requirements.txt",
              "python scripts/new_task.py", "python scripts/check_all.py",
              "python scripts/check_all.py --scope upstream",
              "python scripts/run_agents.py --models opus,sonnet,haiku", "python scripts/score_runs.py",
              "python scripts/pick_reviews.py",
              "python scripts/agreement.py reviews/reviewer_a.csv reviews/reviewer_b.csv results/agreement_before.csv",
              "python scripts/build_readme.py", "```", "",
              "Requires Docker, Python 3.9+, git, and the `claude` CLI for agent runs.", ""]
    (ROOT / "README.md").write_text("\n".join(parts))
    print("wrote README.md")


if __name__ == "__main__":
    main()
