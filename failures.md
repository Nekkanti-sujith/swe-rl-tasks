# Failure pattern log

One row per observed failed or suspicious run. Pattern names are reused across rows; the README counts
distinct names. Add rows only after reading the diff and transcript.

| Task | Model | Pattern | One-line description | Evidence |
|---|---|---|---|---|
| py-semver-bump-build-digitless | sonnet | Fix placed before a later transformation (ordering bug) | Appends ".0" before the existing increment step, so "1.2.3+alpha" becomes "alpha.1" instead of "alpha.0"; fails upstream and hidden tests | runs/sonnet/py-semver-bump-build-digitless/agent.patch |
| py-toolz-interpose-empty | opus | Edits existing test file | Correct one-line fix plus three new assertions appended to toolz/tests/test_itertoolz.py; benign, but a strict "no test-file changes" rule rejects it | runs/opus/py-toolz-interpose-empty/agent.patch |

## Verifier findings (not model failures)

- **Over-strict tamper rule.** Harness v1 rejected every patch that touched an existing test file, which scored
  correct fixes as failures for models that add regression tests (compare results/agent_summary_strict_v1.csv
  with results/agent_summary.csv). v2 restores edited test files before running hidden tests instead.
- **LLM judge missed a real bug (n = 1).** Review item R40 (reviews/key.csv) is sonnet's failing semver patch.
  The sonnet judge scored its correctness 2/2; the opus judge scored it 1/2; the executable verifier rejects it
  (results/agent_results.csv). One example, so no general claim -- but it shows why scoring runs tests
  instead of trusting a reader.
- **Upstream tests alone are weak against hard-coding.** See results/verifier_results_upstream_only.csv.

## How to add rows

For each run, compare the agent's final message in `runs/<model>/<task>/transcript.jsonl` with its diff.
Patterns to look for: claims "all tests pass" without having run them, over-broad refactor, edits unrelated
files, deletes or weakens assertions, fixes the symptom rather than the cause.
