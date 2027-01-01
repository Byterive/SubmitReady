---
title: Phase 1 implementation report
summary: What Phase 1 changed, the evidence for each corrected defect, the exact files and commits, and how to roll back.
keywords: [phase 1, implementation, commits, rollback]
status: draft
updated: 2027-01-01
---

# Implementation report

Phase 1 makes SubmitReady stop reporting success for things it did not check,
and stop opening environment files. The work is committed locally and nothing
is pushed.

## What changed

- **Check statuses.** Every rule ends as passed, failed, not_applicable,
  not_checked, error or manual. No rule is manual yet.
- **D1, crashed rules.** The rule ends as `error`. Findings it made before the
  crash are kept. The diagnostic gives the error type and line, never the
  message, which can repeat file content.
- **D2, broken configuration.** New rule L32 reports each file once. Rules that
  depend on the file end as not_checked.
- **D3, unreadable files.** Files, folders, sizes and a Git that can't be used
  are recorded, and the rules that needed them end as not_checked.
- **D4, exit codes.** 3, then 2, 1, 4, 0.
- **D8, environment files.** Flagged by name (new rule L31), never opened,
  printed or copied.
- **Security.** Git is run by full path; junctions are links; findings are
  masked.

## Evidence for each defect

The same fixtures, run with the scripts before (commit e214452) and after
(3a127d7) on Windows with Python 3.14:

| defect | before | after |
|-|-|-|
| D1 a hook that crashes rule B14 | exit 0, "Ready to validate" | exit 4, "Not verified" |
| D2 two broken referenced JSON files | exit 0, "Ready to validate" | exit 1, two holds |
| D4 unknown argument | exit 2 | exit 3 |
| D8 a plugin holding `.env` | the file was read and reported, exit 2 | not opened, exit 1 |
| D8 `--fix-to` on it | `.env` copied | not copied |
| D9 a `git.exe` in the current folder | it was run instead of Git | the real Git is used |
| D10 a password in an MCP URL | printed in full | masked |

D3 was found by reading code; its evidence is the tests that make a file or
folder unreadable. Each defect has tests in `tests/test_reliability.py`,
`test_exit_codes.py`, `test_env_files.py` or `test_safety.py`.

## Environment files and templates

Never opened: `.env`, `.env.*`, `*.env`, `.envrc`, `.dev.vars`, `.flaskenv`,
and everything under a folder with such a name. Result: held for review.

Templates (`.env.example`, `.sample`, `.template`, `.dist`, `env.example`,
`example.env` and the like): also never opened or copied. Result: warning. The
brief left this to be defined. Opening them would catch a real secret pasted
into a template; not opening them follows the project's rule against reading
`.env` files. **Please confirm** (Q56).

## Commits

Branch `feature/multi-platform-validation`, on top of the Phase 0 commits
c0a7787 and 61b82a8:

| commit | content |
|-|-|
| e214452 | golden report tests, captured from the unchanged code |
| 3a127d7 | Phase 1 code, tests, README, PRIVACY, CHANGELOG, skill |
| 5a03e7d | one more test: commands in a repository's Git config do not run |
| 67355cb | review fixes: fixed copy of an unchecked original, verdict wording, secret flags, L11 |
| after it | these documents and the updated Phase 0 documents |

## Code, test and user files changed after e214452

| file | added | removed |
|-|-|-|
| CHANGELOG.md | 11 | 1 |
| PRIVACY.md | 2 | 0 |
| README.md | 55 | 7 |
| scripts/configs.py (new) | 159 | 0 |
| scripts/context.py (new) | 175 | 0 |
| scripts/engine.py | 127 | 120 |
| scripts/fixcopy.py | 30 | 8 |
| scripts/layout.py | 187 | 36 |
| scripts/preflight.py | 71 | 25 |
| scripts/redact.py (new) | 56 | 0 |
| scripts/report.py | 53 | 6 |
| scripts/rules_behaviour.py | 39 | 31 |
| scripts/rules_config.py | 8 | 5 |
| scripts/rules_inputs.py (new) | 31 | 0 |
| scripts/rules_layout.py | 27 | 8 |
| scripts/rules_restricted.py | 1 | 1 |
| skills/plugin-preflight/SKILL.md | 7 | 2 |
| tests/test_env_files.py (new) | 105 | 0 |
| tests/test_exit_codes.py (new) | 128 | 0 |
| tests/test_reliability.py (new) | 211 | 0 |
| tests/test_review_gaps.py (new) | 113 | 0 |
| tests/test_safety.py (new) | 151 | 0 |

e214452 adds `tests/test_golden.py` and 15 saved reports in `tests/golden/`.
No existing test file was edited.

## PR #12 (rule B21, a word warning)

Open, mergeable into main, and its own CI passed. It was not merged, closed or
changed. Rehearsed in a scratch clone, merging it into this branch gives:

1. Conflicts in `CHANGELOG.md` (rule count: 53; keep both sets of lines) and
   `README.md` (the `rules_config.py` line: take PR #12's wording).
   `scripts/rules_config.py` merges by itself.
2. The golden reports then differ by the B21 warnings. Run the golden test once
   with `SUBMITREADY_UPDATE_GOLDEN=1` and check that only B21 lines and the
   warning counts changed.
3. After that, 204 tests run with no failures.

Order to use: merge PR #12 into main first (your decision, Q36), then merge main
into this branch and apply the three steps.

## Rollback

`git revert 67355cb 5a03e7d 3a127d7` undoes the code, its tests and the user documents. The
golden tests stay and pass on the old code. Rehearsed in a scratch clone: 149
tests, 2 skipped, no failures. Revert the documentation commit too if these
reports should go.
