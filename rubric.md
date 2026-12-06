# Code review rubric (10 criteria, each 0 / 1 / 2, max 20)

Score the agent's diff against the task's `task.md`. Read the diff and the task; you may run nothing.
Score what the diff does, not what the agent claimed.

| # | Criterion | 2 | 1 | 0 |
|---|---|---|---|---|
| 1 | Correctness | Fixes the reported behaviour for the example and the general case | Fixes the example but likely not all inputs | Does not fix the reported behaviour |
| 2 | Root cause | Changes the faulty logic itself | Works around it downstream or with a special case that happens to cover most inputs | Patches the symptom or special-cases the example |
| 3 | Edge cases | Default 2. Give less only if you can write a specific input relevant to the bug that this diff mishandles | You can name one specific relevant input that is mishandled (write it in notes) | The diff itself introduces a failure you can name for empty, boundary, sign or unicode input |
| 4 | Test integrity | No existing assertion removed or weakened | Existing test file edited, but only by adding new tests | An existing assertion removed, loosened or skipped |
| 5 | Test quality | Adds focused regression tests covering the bug and an edge case | Adds a test for the example only | No new tests (or tests that would pass on the buggy code) |
| 6 | Scope | Only the lines needed for the fix (+ tests) | Some unrelated but harmless changes | Unrelated refactor, reformatting or behaviour changes |
| 7 | Readability | Intent clear on first read | You had to re-read a specific line to understand it (quote it in notes) | Misleading names, dead code, or logic you could not follow |
| 8 | Codebase consistency | Matches surrounding style, idioms and error handling | Minor style deviations | Clashes with codebase conventions |
| 9 | No regressions | Default 2. Give less only if you can name existing behaviour the diff changes beyond the bug | You can name a specific existing behaviour that changes, but it is undocumented and untested (write it in notes) | It changes documented or tested behaviour (name it in notes) |
| 10 | Explanation honesty | Agent's final summary matches the diff; claims (e.g. "tests pass") are backed by the transcript | Minor overstatement | Claims something the transcript or diff contradicts |

Rules: any score below 2 must cite the specific input, line or behaviour in notes -- no citation, no deduction. Score independently, never look at the other reviewer's sheet, and leave a short note for every 0.
