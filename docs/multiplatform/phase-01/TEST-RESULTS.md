---
title: Phase 1 test results
summary: Test counts before and after Phase 1 on each environment, what was skipped, and what was not tested.
keywords: [phase 1, tests, baseline, environments]
status: confirmed
updated: 2027-01-01
---

# Test results

Command: `python -m unittest discover -s tests -t .`

## Before (commit 61b82a8, no changes)

| environment | run | passed | skipped | failed |
|-|-|-|-|-|
| Windows 11 (10.0.26300), Python 3.14.6, Git 2.53 | 148 | 146 | 2 | 0 |
| Windows 11, Python 3.13 | 148 | 146 | 2 | 0 |
| Windows 11, Python 3.11.9 | 148 | 146 | 2 | 0 |
| Ubuntu under WSL, Python 3.14.4, Git 2.53 | 148 | 148 | 0 | 0 |

## After (commit 67355cb)

| environment | run | passed | skipped | failed |
|-|-|-|-|-|
| Windows 11, Python 3.14.6 | 202 | 198 | 4 | 0 |
| Windows 11, Python 3.13.17 | 202 | 198 | 4 | 0 |
| Windows 11, Python 3.11.9 | 202 | 198 | 4 | 0 |
| Ubuntu under WSL, Python 3.14.4 | 202 | 199 | 3 | 0 |

Python 3.11.9 is the signed CPython package from NuGet, unpacked into a
temporary folder; nothing was installed. Linux runs used a fresh clone on the
Linux file system as an ordinary user.

## Skipped

| test | Windows | Linux | why |
|-|-|-|-|
| `test_L06_names_differ_only_by_capitals` | skipped | run | needs a case-sensitive file system |
| `test_L26_component_spelling` | skipped | run | same |
| `test_real_permissions` | skipped | run | needs POSIX permissions and a non-root user |
| git script reached through a relative PATH entry | skipped | run | needs a POSIX shell |
| two junction tests | run | skipped | Windows feature |
| `git.exe` in the current folder | run | skipped | Windows behaviour |

So every test ran on at least one environment.

## New tests: 54

| file | tests | covers |
|-|-|-|
| test_golden.py | 1 (five plugins, three formats) | reports match those of the old code |
| test_reliability.py | 20 | D1, D2, D3, statuses, Git unusable |
| test_exit_codes.py | 10 | every code, every combination, JSON on failure, fixed copy |
| test_env_files.py | 7 | names, never opened or copied, hold and warning |
| test_safety.py | 9 | nothing executed, Git lookup and config, junctions, masking, no network import |
| test_review_gaps.py | 7 | fixed copy of an unchecked original, verdict wording, secret flags, L11 |

All fixtures are built in temporary folders; credentials in them are fake and
assembled at run time. Before the change, the tests for the defects failed
against the old code; tests of behaviour that was already right passed. One of
them, the `git.exe` test, passed at first only because
the shell set `NoDefaultCurrentDirectoryInExePath`; the test now removes it.

One new test was dropped while building: it expected a rule with an unknown
result word not to stop the run, which contradicts an existing test. The
existing behaviour was kept.

The seven tests in `test_review_gaps.py` came from a second review pass. All of
them failed against 5a03e7d before the fix in 67355cb.

## Other checks (after)

| command | result |
|-|-|
| `python -I scripts/preflight.py . --verified` | exit 0; the same four warnings and one note as before (Windows and Linux) |
| `claude plugin validate . --profile directory` (2.1.357) | passed with warnings; advice to add an install line to the README |

## Not tested

- macOS.
- Linux with Python 3.11 or 3.13.
- GitHub CI: nothing is pushed.
- The `plugin-preflight` skill in a live Claude session.
- The developer portal's Validate.
