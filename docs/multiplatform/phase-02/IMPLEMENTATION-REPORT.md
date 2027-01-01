# Phase 2 implementation report

Date: 2027-01-02. Branch `feature/multi-platform-validation`, not pushed. SubmitReady 0.1.0, rule set 2027.01.01, JSON schema 1.0.

## Result

SubmitReady is now an installable package with one engine behind four ways in: the `submitready` command, the Python API, a single-file build and the unchanged `scripts/preflight.py` that the Claude plugin uses. Claude is still the only target.

## Before Phase 2

| step | result |
|-|-|
| Merge PR #12 | Checks were green on 4e86923. Merged into main as ae771b8; the run on main passed. |
| Bring main into the branch | 6afd5a5. Conflicts in CHANGELOG.md and README.md only, as the Phase 1 report said. |
| Golden changes | Only B21 findings (hooks: 2, verified: 1), the warning counts, and the saved rule count 50 to 53 in the JSON copies. |
| Regression suite | 204 tests as expected; 4 skipped on Windows, 3 on Linux. No difference to explain. |
| Probe plugins | Three made, in [VALIDATE-DUMMIES.md](VALIDATE-DUMMIES.md). Not run in the portal: that is yours to do. Nothing published. |

## Layout

    submitready/__init__.py   version; the API names, loaded on first use
    submitready/__main__.py   python -m submitready
    submitready/api.py        check, list_rules, versions, report_schema
    submitready/cli.py        "submitready" and the preflight.py options
    submitready/core/         engine, context, layout, configs, redact, report,
                              contract (new), fixcopy, safe_write, images
    submitready/rules/        layout, behaviour, restricted, config, inputs
    submitready/schema/       report.schema.json
    scripts/preflight.py      17-line wrapper, no install needed
    scripts/build_pyz.py      single-file build
    examples/                 Python, Node.js, shell, and a fix-and-recheck loop
    pyproject.toml            pip and pipx; no runtime dependency

The move was one commit (4d1e496) with no behaviour change: the golden reports stayed byte for byte the same.

## Commits

| commit | what |
|-|-|
| 6afd5a5 | merge main (PR #12) |
| 1b9a5dc | probe plugin instructions |
| 4d1e496 | move into the package |
| 5fd9e61 | B14, other wrong-typed fields, unreadable parent .gitattributes |
| 50c1223 | JSON contract, schema, ids |
| cb53f7b | API, command, single-file build |
| f0a5820 | examples; README names the new files |
| 3363ab2 | mask package name and notes; lone surrogates in ids |
| 62bff88, 0652af8 | these documents |
| 46b2cf4 | house findings labelled as SubmitReady's own; shipped schema accepts later 1.x; lone surrogates printed, not fatal |
| after it | documents updated |

cb53f7b was committed with one failing test (the self-check wanted the new script named in the README); f0a5820 fixes it. Every other code commit passed.

46b2cf4 fixes three defects found in review before handover: findings that are SubmitReady's own opinion (B17 script list, three L17 messages, a crashed rule) carried an official documentation link; the schema would have rejected a 1.1 report; and half a surrogate pair in a manifest URL ended Markdown, text and `--out` with exit 3.

## Requirement trace

| requirement | status | evidence |
|-|-|-|
| pip and pipx install | done on Windows; pipx untested on Linux | [TEST-RESULTS.md](TEST-RESULTS.md) |
| Portable execution | done | build_pyz.py; test_the_single_file_build_runs_and_keeps_exit_codes |
| Python API | done | api.py; ApiTest |
| Any working directory | done, with one limit for `python -m` | OtherFolderTest; [CLI-REFERENCE.md](CLI-REFERENCE.md) |
| Versioned JSON, schema, contract tests | done | tests/test_contract.py; cross-checked with jsonschema |
| Stable finding ids | done | FindingIdTest: two folders, inside Git, pinned values on Windows and Linux |
| Verdict apart from eligibility | done | `technical_verdict`, `eligibility` |
| Stable exit codes | done, two changes | [BACKWARD-COMPATIBILITY.md](BACKWARD-COMPATIBILITY.md) |
| Fix instructions for people and machines | done | `fix`, `remediation` |
| Non-interactive | done | tests run with stdin closed |
| Standard library, Python 3.11+ | done | pyproject has no dependencies; tested 3.11, 3.13, 3.14 |
| check, rules list, version | done | CommandTest |
| No unimplemented platform claimed | done | other targets exit 3 |
| preflight.py kept, no install needed | done | clean copy with `python -I`, and one live headless run of the skill |
| B14 malformed headers | done | tests/test_malformed_fields.py |
| Unreadable parent .gitattributes | done | ParentGitattributesTest |
| Both verdicts with --fix-to | done | test_fix_to_reports_both_verdicts |
| Eligibility unknown without evidence | done | always unknown; `--verified` is recorded as the caller's claim |
| Python, Node.js, shell examples | done; Node not run on Linux | examples/, tests/test_examples.py |
| External project loop | done | examples/fix_loop.py |
| Install, upgrade, uninstall, reinstall | done | [TEST-RESULTS.md](TEST-RESULTS.md) |
| Documents and REVIEW.md | done | this folder |
| No push, PyPI, listing or Phase 3 | held | |

## Choices I made that you may want to change

1. A finding id is the rule id plus 12 hex digits of SHA-256 over the rule, the path inside the plugin and either the rule's own key or the redacted detail with free-standing numbers blanked.
2. `technical_verdict` is one of passed, held, blocked, incomplete, not_run, and follows the exit code.
3. `severity` repeats `result`. The affected file is `path` and the recommended fix is `fix`, as before.
4. The API names are `list_rules`, `versions` and `report_schema`, because `rules`, `schema` and `version` would collide with package names.
5. `remediation.automatic` is "yes" only for L04 and L31.
6. The eligibility line is printed by `submitready check`, not by preflight.py, so its reports stay as they were.
7. The version stays 0.1.0, matching plugin.json.
8. Server `headers`, `env` and `args` of the wrong type are now reported too. This goes a little past the B14 request: each was a silent pass.

## Files

`git diff -M 6afd5a5 46b2cf4` without docs/: 50 files, +2227 -257. The list is in [REVIEW.md](REVIEW.md).

## Rollback

    git revert --no-edit 46b2cf4 3363ab2 f0a5820 cb53f7b 50c1223 5fd9e61 4d1e496

Rehearsed in a scratch clone: no conflicts, 204 tests pass. Of the documents, only VALIDATE-DUMMIES.md and what the later document commits added remain. To undo the merge of main as well: `git revert -m 1 6afd5a5`.
