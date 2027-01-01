# Phase 3 test results

Run on 2027-01-02. Command: `python -m unittest discover -s tests -t .`

| Environment | Before (34546dc) | After (3bc45cb) |
| - | - | - |
| Windows 11, Python 3.14 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Windows 11, Python 3.13.17 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Windows 11, Python 3.11.9 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Linux (WSL Ubuntu), Python 3.14 | 272 OK, 4 skipped | 410 OK, 4 skipped |

Also:

| Check | Result |
| - | - |
| Self-check `python -I scripts/preflight.py . --verified` | ready: nothing blocks or holds (B21 warnings on documents) |
| The suite with the date set to 2030-01-01 (at 8bb0ce7) | 408, no failures |
| pip install, upgrade, uninstall, reinstall (Windows, at 8bb0ce7) | ok, 53 rules, schema 1.1 |
| pipx the same (Windows, at 8bb0ce7) | ok |
| Reports checked with the jsonschema library | 7 of 7 valid |
| A copy from `git archive`, nothing installed (at 8bb0ce7) | runs |
| Rollback of all four Phase 3 commits | 272 OK |
| Migration of 18 real findings from 34546dc | all matched |

New tests: tests/test_rule_examples.py (106) and tests/test_evidence.py (30), plus frozen-schema, digest and migration tests.

Changed tests: the pinned ids and ruleset digest (expected), the saved reports (only the per-finding `checked` date and added source lines), and one test of the removed tables, replaced by metadata tests.

GitHub CI run 53192017938 on 4532cf6 (pushed on 2027-01-02 after approval): passed, 410 tests on Linux with Python 3.11 and 3.13, 3 skipped each, self-check ready.

Not run: macOS; the Linux install lifecycle; the skill in a live Claude session (its file and the script it calls by name are unchanged); the developer portal.
