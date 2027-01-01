---
title: Phase 4A test results
summary: Environments, CI, comparisons and what was not tested.
keywords: [phase 4a, tests, review]
status: final
updated: 2027-01-02
---

# Test results

Command: `python -m unittest discover -s tests -t .`. Before Phase 4A: 410 tests. After: 463. No test was removed. Coverage was not measured with a coverage tool.

| Environment | Result |
| - | - |
| Windows, Python 3.14 | 463 run, no failures, 6 skipped |
| Windows, Python 3.13 | 463 run, no failures, 6 skipped |
| Windows, Python 3.11 | 463 run, no failures, 6 skipped |
| Linux (WSL), Python 3.14 | 463 run, no failures, 4 skipped |
| GitHub Actions, 1ea5d29, Python 3.11 and 3.13 | 463 run, no failures, self-check ready |
| Clean copy with docs/multiplatform deleted | 463 run, no failures, 6 skipped; self-check ready |

CI run: https://github.com/Byterive/SubmitReady/actions/runs/53196935615. One warning: two actions target Node.js 20.

Also run on Windows:

- Self-check with --verified: nothing blocks or holds. Without it the repository is blocked by L28, as before.
- pip and pipx install, upgrade, uninstall and reinstall from built wheels (before the last correction commit; packaging did not change in it).
- JSON output of seven runs validated against the schema with jsonschema.
- The Python and shell integration examples.

## Existing tests whose expectations changed

| Test | Change | Why |
| - | - | - |
| test_L09_link | block to warning | approved L09 change |
| L09 failing example | pointer moved into a skill | it must still block |
| test_server_env_warns and B19 example | server command is npx | approved B19 change |
| listing-field test (L29) | warning to note | judgement call |
| saved reports | L30 and L17 fix wording, one "Disagrees with" line | approved L17 change |
| rule-set pin | 2027.01.02.1 | rules changed |

Saved finding ids and the frozen 1.0 schema are unchanged; a frozen 1.1 schema was added.

## Review before push

A second review found six gaps that the first round of tests missed. Each was confirmed with a fixture, fixed and covered by a test (commit 07ca173):

1. A fixed copy could exit 4 for a link it did not contain.
2. An absolute link into the checkout passed as inside the plugin.
3. A submodule named only in .gitmodules no longer blocked.
4. Any https address in mcpServers escaped L21, including ones B06 does not see.
5. L33 passed over an unreadable hook file and named hook files.
6. A fullwidth look-alike beside kanji only warned.

## Not tested

- The portal: no Validate run.
- macOS, and Linux on 3.11 or 3.13 outside CI.
- pipx on Linux.
- The skill in a live Claude session.
