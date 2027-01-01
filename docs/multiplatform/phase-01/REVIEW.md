---
title: Phase 1 consolidated review
summary: Everything needed to review Phase 1 without the development environment, including the requirement trace and the full code diff.
keywords: [phase 1, review, diff, requirements]
status: draft
updated: 2027-01-01
---

# SubmitReady Phase 1: consolidated review

**Repository:** Byterive/SubmitReady. **Branch:** feature/multi-platform-validation,
local only, nothing pushed, published or merged. **Code reviewed here:** commits
e214452, 3a127d7, 5a03e7d and 67355cb. Phase 2 is not started.

## Summary

- All five targeted defects are fixed: crashed rules (D1), broken configuration
  (D2), unreadable files (D3), exit codes (D4), environment files (D8).
- Two more were found and fixed: a planted `git.exe` was run (D9), and
  credentials in commands and URLs were printed in full (D10).
- 202 tests, no failures: Windows with Python 3.11.9, 3.13.17 and 3.14.6, and
  Linux (WSL) with 3.14.4. Before: 148.
- **Check first:** a credential inside `.env` used to block (exit 2) and is now a
  hold (exit 1), because the file is no longer opened. See Backward compatibility.
- **To confirm:** environment templates are not opened and only warn (Q56); an
  unusable configuration file is a hold (Q55).
- Not tested: macOS, Linux on Python 3.11, GitHub CI, a live Claude session.

## Requirement trace

| requirement | state | evidence |
|-|-|-|
| record Q43-Q54 | done | Approved decisions, below |
| review PR #12; do not touch it | done | Implementation report, PR #12 |
| standalone product, interfaces, one engine | designed, not built | Architecture amendment, below |
| future CLI commands | designed, not built | Architecture amendment, below |
| result contract, technical verdict apart from eligibility | designed; partly reported now | Architecture amendment, below |
| 12-phase roadmap, research and decisions kept | done | Roadmap, below |
| D1 crashed rules | done | test_reliability.py |
| D2 invalid referenced configuration, reported once | done | test_reliability.py; skill, command and agent paths are not looked up |
| D3 unreadable files, kinds told apart | done, one gap | test_reliability.py; unreadable `.gitattributes` above the plugin shows as error |
| D4 exit codes and precedence | done | test_exit_codes.py, every combination |
| D8 environment files and templates | done | test_env_files.py |
| exactly one status per rule | done; `manual` unused | test_reliability.py |
| never execute or import plugin code or hooks | done | test_safety.py |
| no unsafe symlinks or junctions | done | test_safety.py, test_layout.py |
| no credentials in reports or exceptions | done, by pattern | test_safety.py; limits in Security review |
| source never modified; no report over inspected files | done | snapshot tests; `--out --replace` can replace a repository file outside the plugin |
| inspected content can't steer programs or imports | done | test_safety.py |
| offline; safe fix copy; Git runs nothing from the repository | done | test_safety.py, test_fixcopy.py |
| baseline, golden output, defects reproduced before fixing | done | Test results; commit e214452 |
| tests listed in the brief, synthetic fixtures, none weakened | done | Test results; no existing test file edited |
| existing functionality and rule ids, JSON field types | done, with the listed changes | golden tests; Backward compatibility |
| no new runtime dependency | done | standard library only |
| existing Claude plugin still works | **partial** | `claude plugin validate` and self-check pass; the skill was not run in a live session |
| changes documented | done | README, PRIVACY.md, CHANGELOG.md, skill |
| deliverables and this file, committed locally | done | docs/multiplatform/phase-01/ |
| no push, publish, merge or Phase 2 | done | |
| Q50, Q53: test B01 and B02 in Validate | **not done** | needs the portal; Q57 |


## Approved decisions (2027-01-01)

| id | decision | answer |
|-|-|-|
| Q43 | package SubmitReady for other platforms | D: command line only for now |
| Q44 | order of new targets | A: OpenAI, Antigravity, Gemini CLI |
| Q45 | exit code for a check that did not run | A: new code 4 |
| Q46 | target when none is given | A: Claude |
| Q47 | native validators | A: opt-in `--native` |
| Q48 | Gemini CLI depth | A: basic, marked legacy |
| Q49 | Claude checklist gaps | A: before new platforms |
| Q50 | B02, local server blocks | C: keep until a dummy plugin is run through Validate |
| Q51 | Phase 0 branch | A: keep local |
| Q52 | Gemini app, Gemini Enterprise, Connected Apps, marketplace files | A: all out of scope |
| Q53 | B01, command hooks block | C: keep until tested in Validate |
| Q54 | `.env` file found by name | B: hold |

## Architecture amendment

SubmitReady is an independent validator for several platforms. The command line
is the main interface, and other projects call it while they develop, build and
release. It stays useful whether or not any marketplace lists it.

```mermaid
flowchart TB
  E[one validation engine and rule set]
  E --> API[Python API]
  API --> CLI[command line]
  API -.-> M[MCP server, optional, later]
  CLI --> C[Claude plugin]
  CLI -.-> O[OpenAI plugin]
  CLI -.-> G[Antigravity plugin]
  CLI -.-> A[GitHub Action, shell, Node.js, Go]
```

No interface holds platform rules of its own.

**Commands intended** (built in later phases):
`submitready check PATH` with `--target`, `--compatibility`, `--all-targets`,
`--format json`, `--fix-to`, a `.zip` path; `submitready rules list`;
`submitready version`. `preflight.py` keeps working as it does.

**Requirements:** install by pip or pipx, or run portably; work from any folder;
Windows, Linux and macOS; no prompts; JSON with a versioned schema; stable exit
codes; no AI subscription; standard library at run time; Python 3.11 or later.

**Result contract** (Phase 2 fixes the schema). "Now" is what Phase 1 reports.

| field | now |
|-|-|
| schema version, SubmitReady version, rule-set version, target | no |
| inspected package | `plugin` |
| technical verdict | `verdict` |
| publishing eligibility status | no |
| exit code | `exit_code` |
| total, passed, failed, not applicable, not checked, error, manual | `check_counts` |
| finding id | `rule` (a per-finding id is not defined yet) |
| severity, file, description, fix, source, date | `result`, `path`, `detail`, `fix`, `source`, `checked` |
| line number | only inside some descriptions |
| automatic fix availability, evidence type, confidence, how to revalidate | no |

**Technical validation and eligibility are separate.** A technical pass says
nothing about whether the publisher may submit or whether a marketplace will
approve. Eligibility is reported only from stated facts, and otherwise as
unknown. Nothing is made up to fill a field.

## Implementation report

Phase 1 makes SubmitReady stop reporting success for things it did not check,
and stop opening environment files. The work is committed locally and nothing
is pushed.

### What changed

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

### Evidence for each defect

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

### Environment files and templates

Never opened: `.env`, `.env.*`, `*.env`, `.envrc`, `.dev.vars`, `.flaskenv`,
and everything under a folder with such a name. Result: held for review.

Templates (`.env.example`, `.sample`, `.template`, `.dist`, `env.example`,
`example.env` and the like): also never opened or copied. Result: warning. The
brief left this to be defined. Opening them would catch a real secret pasted
into a template; not opening them follows the project's rule against reading
`.env` files. **Please confirm** (Q56).

### Commits

Branch `feature/multi-platform-validation`, on top of the Phase 0 commits
c0a7787 and 61b82a8:

| commit | content |
|-|-|
| e214452 | golden report tests, captured from the unchanged code |
| 3a127d7 | Phase 1 code, tests, README, PRIVACY, CHANGELOG, skill |
| 5a03e7d | one more test: commands in a repository's Git config do not run |
| 67355cb | review fixes: fixed copy of an unchecked original, verdict wording, secret flags, L11 |
| after it | these documents and the updated Phase 0 documents |

### Code, test and user files changed after e214452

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

### PR #12 (rule B21, a word warning)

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

### Rollback

`git revert 67355cb 5a03e7d 3a127d7` undoes the code, its tests and the user documents. The
golden tests stay and pass on the old code. Rehearsed in a scratch clone: 149
tests, 2 skipped, no failures. Revert the documentation commit too if these
reports should go.

## Test results

Command: `python -m unittest discover -s tests -t .`

### Before (commit 61b82a8, no changes)

| environment | run | passed | skipped | failed |
|-|-|-|-|-|
| Windows 11 (10.0.26300), Python 3.14.6, Git 2.53 | 148 | 146 | 2 | 0 |
| Windows 11, Python 3.13 | 148 | 146 | 2 | 0 |
| Windows 11, Python 3.11.9 | 148 | 146 | 2 | 0 |
| Ubuntu under WSL, Python 3.14.4, Git 2.53 | 148 | 148 | 0 | 0 |

### After (commit 67355cb)

| environment | run | passed | skipped | failed |
|-|-|-|-|-|
| Windows 11, Python 3.14.6 | 202 | 198 | 4 | 0 |
| Windows 11, Python 3.13.17 | 202 | 198 | 4 | 0 |
| Windows 11, Python 3.11.9 | 202 | 198 | 4 | 0 |
| Ubuntu under WSL, Python 3.14.4 | 202 | 199 | 3 | 0 |

Python 3.11.9 is the signed CPython package from NuGet, unpacked into a
temporary folder; nothing was installed. Linux runs used a fresh clone on the
Linux file system as an ordinary user.

### Skipped

| test | Windows | Linux | why |
|-|-|-|-|
| `test_L06_names_differ_only_by_capitals` | skipped | run | needs a case-sensitive file system |
| `test_L26_component_spelling` | skipped | run | same |
| `test_real_permissions` | skipped | run | needs POSIX permissions and a non-root user |
| git script reached through a relative PATH entry | skipped | run | needs a POSIX shell |
| two junction tests | run | skipped | Windows feature |
| `git.exe` in the current folder | run | skipped | Windows behaviour |

So every test ran on at least one environment.

### New tests: 54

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

### Other checks (after)

| command | result |
|-|-|
| `python -I scripts/preflight.py . --verified` | exit 0; the same four warnings and one note as before (Windows and Linux) |
| `claude plugin validate . --profile directory` (2.1.357) | passed with warnings; advice to add an install line to the README |

### Not tested

- macOS.
- Linux with Python 3.11 or 3.13.
- GitHub CI: nothing is pushed.
- The `plugin-preflight` skill in a live Claude session.
- The developer portal's Validate.

## Security review

A self-review by the author of the code. It is not an independent audit.

### Found during Phase 1 (not in the Phase 0 list)

**D9, running a program from the checked folder (high).** The old code started
`git` by name with the checked folder as working directory. On Windows that
search includes the current folder, so a `git.exe` placed in a plugin ran when
the checker was started from inside it. Reproduced with a renamed Windows tool.
Fixed: Git is looked up only in absolute PATH entries outside the folder and run
by full path.

**D10, credentials printed in full (high).** B01, B03 and B05 printed hook
commands and URLs as written, so a token or URL password appeared in the report.
Fixed: every finding, reason and error message is masked, and text is masked
before it is cut short. A second review pass found that a value after a flag and
a space (`--api-key VALUE`, which is also how a server's `args` list is printed),
`-u user:password` and `Authorization: token VALUE` still came through. Fixed in
67355cb.

### Requirements

| requirement | how | test |
|-|-|-|
| never execute or import plugin code or hooks | files are only read | planted `json.py`, `report.py`, hook script and `git.bat` leave no marker |
| no unsafe symlinks or junctions | both are links: listed, never entered or read | junction tests; existing symlink tests |
| no credentials in reports or exceptions | `redact.py`; crash diagnostics omit the message | masking test in three formats |
| never modify the source | unchanged design | snapshot before and after |
| no report over inspected files | `safe_write` refuses paths inside the plugin | existing tests |
| inspected content can't steer programs or imports | full path to Git; `GIT_*` variables dropped | D9 and environment tests |
| offline by default | no network module; Git with protocols and lazy fetch off | import scan of every script |
| safe fix copy | unchanged writer; environment files left out | copy tests |
| Git listing runs nothing from the repository | `fsmonitor`, untracked cache and hooks disabled; `ls-files` and `rev-parse` only | a repository config with commands: plain Git runs one, the checker none |

### Results that looked better than the check was

Also found on the second pass and fixed in 67355cb: a fixed copy could exit 0
although the original had a folder that could not be listed, or a Git that could
not be used; a verdict said "Can be submitted" while checks had not run; and
L11 passed after its Git listing failed.

### Environment files

Refused in `layout.read_bytes`, by the name asked for and by the name on disk,
and skipped by the fixed copy. A test records every file opened during three
report formats and `--fix-to`.

### What stays open

- **Names decide.** A secret in a file with an ordinary name is read like any
  text. A hard link to `.env` is not recognised.
- **Masking works by shape and context.** A secret with no known shape, after an
  unusual word or flag (a short one such as `-p`), can still appear in a command
  shown by B01 or B03.
- **Templates are not scanned,** so a real secret in `.env.example` is not
  reported as a credential; the template itself is a warning.
- **`--out --replace`** can replace a file in the repository outside the plugin
  folder, because you name it.
- **Large files** are read whole into memory.
- **Git installed inside the checked folder** (checking a home folder or drive
  root) is not used; Git-dependent checks then show as not_checked.

## Backward compatibility

### Unchanged

- The command, its options and the default target.
- All 50 rule ids and the severity names.
- Every old JSON key, with the same type.
- Markdown, text and JSON output for plugins with nothing incomplete: five
  golden plugins match the old code exactly (JSON: the old keys).
- The fixed copy's fixes.

### Read this first

**A credential inside a `.env` file now gives a lower result.** The old code
opened the file and B13 blocked (exit 2). The file is no longer opened, so the
result is the L31 hold (exit 1). A CI job that fails only on 2 now passes it.

### Changed

| change | effect |
|-|-|
| exit code 4 | new: incomplete |
| usage errors | 2 became 3 |
| failure inside the checker | 1 (a traceback) became 3 |
| a plugin that exited 0 | can now exit 1 (environment file, unusable configuration) or 4 |
| rule count | `rules` is 52: L31 and L32 added |
| new JSON keys | `exit_code`, `check_counts`, `checks`, `problems`; on exit 3, an object with `error` |
| verdict | "Not verified" when checks did not run, also beside holds; with blocks it adds how many did not run |
| verdict for L31 and L32 holds | "SubmitReady holds N items for you to check", not "a reviewer will read it first" |
| `--fix-to` | keeps what was not checked in the original, so the copy can't turn it into a pass |
| L11 | not_checked when git cannot list the repository |
| report | a "Not checked" section when something was not covered |
| masked text | commands and URLs in findings can show `abcd...****` |
| L25 | gives the line number instead of quoting the line |
| junctions | were followed inside the folder; now a link, which L09 blocks |
| a referenced file that git ignores | was read; now reported as not in the plugin |
| unreadable `plugin.json` | was "there is no plugin.json" (L01, blocks); now incomplete |
| a hook or server running a script that is not there | passed silently; now B08 is not_checked |
| a Git checkout without a usable Git | passed silently; now L07, L08 and L09 are not_checked |
| `GIT_*` variables of the caller | ignored, except `GIT_EXEC_PATH` |

### For code that imports the scripts

There is no public Python API yet. Inside the scripts: `Context` moved to
`context.py` (still importable from `engine`), `Result` gained `checks` and
`problems`, `rule()` takes `applies`, and `fixcopy.write_copy` takes an optional
`skipped` list.

## Remaining issues

### Decisions waiting

| id | question | options | recommended |
|-|-|-|-|
| Q36 | merge PR #12 | yes; no | yes |
| Q55 | result for an unusable configuration file (L32) | keep hold; block; test in Validate first; warning | keep hold: the checklist says blocks for `hooks/hooks.json` only |
| Q56 | environment templates | not opened, warning; scanned like text; not opened, hold; not opened, note | not opened, warning |
| Q57 | the dummy plugin for B01 and B02 (Q50, Q53) | I build it and you run Validate before Phase 4; leave until Phase 4 | build before Phase 4 |
| Q58 | layout of the installable package (Phase 2) | see PHASE-02-HANDOFF.md | move the code into a package, keep `preflight.py` |

Also still open from before: Q37, Q38, Q39, Q41, Q42.

### Known limitations

- Paths to skills, commands, agents and output styles are not checked for
  existence. Only hook, MCP and LSP configuration is.
- B14 still fails on a hook whose `headers` is not an object. It now shows as
  `error`, not as a pass.
- An unreadable `.gitattributes` above the plugin ends L08 as `error` rather
  than not_checked.
- D5: one check date for all rules. D7: the file list is read twice per run.
- D6: `rules_behaviour.py` (634 lines) and `rules_layout.py` (617) were already
  over the 400-line budget and grew slightly. Splitting them needs approval.
- The security limits in SECURITY-REVIEW.md.
- With `--fix-to`, the exit code and findings describe the copy. The copy leaves
  environment files out, so it can be clean while the original still has one;
  the list of changes says so.
- `--list-rules` does not say when a rule applies.

## Phase 2 handoff

Not started. It needs the Phase 1 review first, and Q58.

### What Phase 1 leaves ready

- `engine.run(folder, options)` returns findings, a status per rule and the
  files that could not be inspected. It prints nothing.
- The renderers take that result and return a string.
- Exit codes are decided in one place, `Result.exit_code()`.

### Recommended design

```text
submitready/
  __init__.py     version, public names: check(), list_rules()
  api.py          check(path, target="claude", verified=False) -> Result
  cli.py          check, rules list, version
  core/           today's engine, context, layout, configs, redact, report ...
  rules/          today's rule modules
scripts/preflight.py   thin wrapper, same options as today
pyproject.toml
```

- **API first:** the command line only parses arguments and calls `check()`.
- **Contract:** a `schema_version` string and a JSON schema kept in the
  repository, with a test that fails when a field changes type.
- **Eligibility:** its own field with `unknown` as the default, never derived
  from the technical verdict.
- **Finding id:** a stable hash of rule, path and description, so a CI job can
  compare runs.
- **Line numbers:** a `line` field where a rule knows it; null elsewhere.

### Q58: where the package lives

| option | for | against |
|-|-|-|
| A. move the code into `submitready/`, keep `scripts/preflight.py` | one copy, normal pip layout | the plugin's file layout changes; the skill and README need a check |
| B. package points at `scripts/` | nothing moves | flat modules named `engine`, `layout`, `report` would collide in site-packages |
| C. `src/submitready/` | cleanest for packaging | deeper paths inside a plugin |
| D. a separate repository for the package | plugin untouched | two copies of the rules, which the brief rules out |

Recommended: A.

### To check before building

- The skill runs `scripts/preflight.py` from the plugin folder, without any
  install. That must keep working.
- `pyproject.toml` is a file the directory accepts only from Verified
  organizations (rule L28). SubmitReady already needs that status for its
  scripts.
- Rule modules register themselves on import into one global registry.
- The package name `submitready` on PyPI: availability unknown.

## Roadmap

Revised when Phase 0 was approved: SubmitReady is a standalone product whose
main interface is the command line (02-ARCHITECTURE.md
section 12). Rollback is reverting the phase's commits unless a row says more.
Nothing is pushed or merged without approval.

```mermaid
flowchart LR
  P1[1 reliability] --> P2[2 CLI, API, contract] --> P3[3 metadata]
  P3 --> P4[4 Claude]
  P3 --> P5[5 adapters]
  P5 --> P6[6 OpenAI]
  P5 --> P7[7 Antigravity]
  P5 --> P8[8 Gemini CLI]
  P4 --> P5
  P6 --> P9[9 compatibility]
  P7 --> P9
  P8 --> P9
  P9 --> P10[10 fixes, native validators] --> P11[11 ZIP, CI] --> P12[12 release]
```

Phase 4 comes before Phase 5 because Q49 puts the Claude gaps ahead of new
platforms.

### Phase 1: reliability, security and silent passes

- **State:** built, waiting for review (phase-01/REVIEW.md).
- **Needs:** Q45, Q54.
- **Tasks:** check statuses; D1, D2, D3, D4, D8; the security requirements;
  golden reports.
- **Files:** scripts/, tests/, README, PRIVACY.md, CHANGELOG.md, skill.
- **Accept:** AC9, AC14 to AC17; old JSON keys unchanged.
- **Test:** unit, regression, security, golden.
- **Rollback:** revert; exit codes return to their old values.

### Phase 2: standalone CLI, Python API and automation contract

- **Needs:** Phase 1.
- **Tasks:** an importable `submitready` package; `check`, `rules list` and
  `version` commands; `preflight.py` kept as it is; installation by pip and
  pipx; the versioned JSON schema; technical verdict separate from publishing
  eligibility.
- **Files:** pyproject.toml and the package (new), preflight.py, report.py,
  README, tests.
- **Accept:** AC21 to AC24.
- **Test:** install into a clean environment, run from another folder, schema
  test, golden.
- **Rollback:** remove the package; the scripts still run alone.

### Phase 3: rule metadata, evidence and sources

- **Needs:** Phase 2.
- **Tasks:** evidence type, confidence and per-rule date; sources.py; ruleset
  version; meta-test; richer `rules list`.
- **Files:** engine.py, sources.py (new), rule modules, report.py, tests.
- **Accept:** AC11, AC12; findings and exit codes unchanged.
- **Test:** golden, meta.
- **Rollback:** revert; no behaviour depends on it.

### Phase 4: Claude validation improvements

- **Needs:** Phase 3. The dummy-plugin Validate run for B01 and B02 (Q50, Q53).
- **Tasks:** lockfile rules, hook events and types, LSP commands, bun and deno
  runs, L09 split, manual checks for names and policy. Split the two oversized
  rule files only with approval to move code.
- **Files:** rule modules, README, tests.
- **Accept:** each gap in the audit is closed or listed as not checked.
- **Test:** unit; real-world spot check on kickoff and guidebook.
- **Rollback:** per rule module.

### Phase 5: platform adapters

- **Needs:** Phases 3 and 4; Q46.
- **Tasks:** adapter base and Claude adapter; detect.py; manifests.py; move
  front matter parsing to a shared module; `--target claude`; rules_skills.py.
- **Files:** adapters/, detect.py, manifests.py, frontmatter.py, CLI, engine.py,
  layout.py, rule modules, tests.
- **Accept:** `--target claude` output equals no target; the detection table is
  tested, ambiguous cases included; AC8.
- **Test:** golden, unit.
- **Rollback:** revert; no other platform exists yet.

### Phase 6: OpenAI validation

- **Needs:** Phase 5; re-read the OA pages; Q44.
- **Tasks:** manifest, listing (upload and final limits), skills, size limits,
  icons, hooks and apps, Claude-only parts, manual checks including the
  skills-only publisher limit and local execution.
- **Files:** adapters/openai.py, rules_openai.py, sources.py, tests, README.
- **Accept:** every error family in OA-ERRORS is a rule or listed as not
  checked; the eligibility notice is on every OpenAI report.
- **Test:** unit at each limit; one hand-made upload compared if the account
  allows, without submitting.
- **Rollback:** remove the adapter and module.

### Phase 7: Antigravity validation

- **Needs:** Phase 5; re-read the AG pages.
- **Tasks:** both manifest locations, schema checks without fetching the
  schema, naming, marketplace fields, logo, ignored files, hooks and MCP.
- **Files:** adapters/antigravity.py, rules_antigravity.py, sources.py, tests.
- **Accept:** the documentation's examples pass; each documented pitfall fails.
- **Test:** unit; compare with `agy plugin validate` once installed.
- **Rollback:** remove the adapter and module.

### Phase 8: Gemini CLI validation (legacy)

- **Needs:** Phase 5; Q48.
- **Tasks:** manifest, name and folder, TOML commands and policies, skills,
  hooks path, settings, shutdown notice.
- **Files:** adapters/gemini_cli.py, rules_gemini.py, tests.
- **Accept:** labelled legacy on every report.
- **Test:** unit.
- **Rollback:** remove the adapter and module.

### Phase 9: cross-platform compatibility

- **Needs:** Phases 6 and 7; 8 if kept.
- **Tasks:** `--all-targets`, `--compatibility`, JSON keys, combined exit code,
  skill update.
- **Files:** CLI, report.py, engine.py, skill, README, tests.
- **Accept:** AC5 to AC7, AC13; ambiguous packages are never guessed.
- **Test:** integration, compatibility.
- **Rollback:** revert; single targets keep working.

### Phase 10: safe fixes and native validators

- **Needs:** Phase 9; Q47.
- **Tasks:** shared safe fixes for new targets; `--native` runner.
- **Files:** native.py (new), fixcopy.py, adapters, PRIVACY.md, README.
- **Accept:** nothing external runs without the flag; the inspected folder is
  unchanged.
- **Test:** fake executables, timeout, huge output, security.
- **Rollback:** remove the flag.

### Phase 11: ZIP inspection and CI/CD

- **Needs:** Phases 2 and 5.
- **Tasks:** read a `.zip` with `zipfile` without extracting, with entry and
  size limits and no path escapes; a GitHub Action and shell, Node.js and Go
  examples that call the CLI and read its JSON.
- **Files:** archive.py (new), context.py, layout.py, action definition, docs,
  tests.
- **Accept:** a ZIP gives the same findings as its folder; hostile archives are
  refused; environment files in an archive are never decompressed.
- **Test:** security (zip bombs, traversal, links), integration.
- **Rollback:** remove ZIP input and the action.

### Phase 12: real-world testing, packaging and release

- **Needs:** all chosen phases.
- **Tasks:** the read-only repository runs, Linux, macOS and Python 3.11 runs,
  plugin packages per platform (Q43: command line first), docs, version.
- **Files:** docs, manifests, README, PRIVACY.md, CHANGELOG.md.
- **Accept:** 08-ACCEPTANCE-CRITERIA.md traced
  with evidence.
- **Test:** real-world, compatibility and security tests and the full suite on
  each system.
- **Rollback:** do not tag the release.

### Superseded: the ten-phase sequence of Phase 0

Replaced on 2027-01-01. Kept so that older references can be followed.

| Phase 0 number | Phase 0 name | now |
|-|-|-|
| 1 | stop silent passes | 1 |
| 2 | rule metadata and sources | 3 |
| 3 | Claude gaps and conflicts | 4 |
| 4 | adapters and targets | 5 |
| 5 | OpenAI profile | 6 |
| 6 | Antigravity profile | 7 |
| 7 | Gemini CLI profile | 8 |
| 8 | all targets and compatibility | 9 |
| 9 | native validators and per-target fixes | 10 |
| 10 | real-world validation and release | 12 |
| none | new | 2 and 11 |

No time estimate is given: there is no measured basis for one.

## Appendix: full diff, 61b82a8 to 67355cb

The 15 saved golden reports in tests/golden/ are left out.

~~~~diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d3a886c..fca40ee 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -2,7 +2,7 @@
 
 ## 0.1.0 (unreleased)
 
-- First version: 50 rules from the plugin pre-submission checklist, the plugins
+- First version: 52 rules from the plugin pre-submission checklist, the plugins
   reference and the build guide, read on 31 December 2026.
 - L28: files accepted only from Verified organizations, from the portal's
   Validate report of 31 December 2026.
@@ -12,6 +12,16 @@
 - Markdown, text and JSON reports with a fix step for each finding; credentials
   are masked.
 - `--fix-to` writes a fixed copy to a new folder and checks the copy.
+- Every rule has a status. A check that crashed or could not read what it needs
+  is never counted as passed.
+- Exit code 4 means incomplete. Usage errors and failures inside the checker exit
+  3 (they were 2 and 1).
+- Environment files are flagged by name (L31) and never opened or copied.
+- Broken, missing or unusable configuration files are reported (L32).
+- Git is run by its full path, never from the folder being checked, and `GIT_*`
+  variables from the caller are ignored.
+- Commands and URLs in findings are masked before they are shown.
+- New JSON keys: `exit_code`, `check_counts`, `checks`, `problems`.
 - `plugin-preflight` skill.
 - Tests on dummy plugins, including shapes of five plugins the directory sent
   back, and a self-check.
diff --git a/PRIVACY.md b/PRIVACY.md
index 5aa6377..8365512 100644
--- a/PRIVACY.md
+++ b/PRIVACY.md
@@ -6,6 +6,8 @@ SubmitReady runs on your own computer and sends nothing anywhere.
   `.gitattributes` files in the folders above it up to the repository root. If the
   folder is a Git checkout, it runs `git ls-files` and `git rev-parse` there to
   list the files Git would commit.
+- **What it never reads:** environment files, such as `.env`, and their
+  templates. It lists them by name and does not open or copy them.
 - **What it writes:** only what you ask for: a report file (`--out`) or a fixed copy
   in a new folder (`--fix-to`). It refuses to write inside the plugin it checks,
   over an existing file (unless you pass `--replace` for a report), or through a
diff --git a/README.md b/README.md
index 07a3e43..1d9c6bf 100644
--- a/README.md
+++ b/README.md
@@ -35,34 +35,79 @@ portal. Command hooks, local servers and pinned packages are then reported as
 allowed or held instead of blocking, and scripts and other restricted files are
 not reported. Without it, those files block.
 
-Exit codes: 0 nothing blocks or holds, 1 a reviewer hold, 2 something blocks,
-stops validation or would be refused, 3 the folder could not be checked.
+### Exit codes
+
+The first that applies wins.
+
+| code | meaning |
+| - | - |
+| 3 | usage error, or the folder could not be checked |
+| 2 | something blocks, stops validation or would be refused |
+| 1 | held for a reviewer |
+| 4 | incomplete: a check crashed or could not read what it needs |
+| 0 | none of the above |
+
+Code 0 means that every automated check ran and nothing blocks or holds. It does
+not mean that the directory will accept the plugin, or that you are allowed to
+publish it. A run with warnings still exits 0.
+
+### Check statuses
+
+Every rule ends with one status, shown in the JSON report under `checks`:
+`passed`, `failed` (it found something; a finding of any result except Note),
+`not_applicable`, `not_checked` (something it needs was missing, unreadable or
+not valid), `error` (the rule crashed) or `manual` (no rule uses this yet).
+`not_checked` and `error` are never passes: they are listed in every report,
+whatever the exit code. A status says how far a check ran; a finding's result
+says how serious the problem is.
+
+### Environment files
+
+A file named `.env`, `.env.something`, `something.env`, `.envrc`, `.dev.vars` or
+`.flaskenv`, and everything in a folder with such a name, is **never opened,
+printed or copied**. It is reported by name as held for a reviewer (rule L31),
+because the checker can't know what is in it. Files that git ignores are not
+part of the plugin and are not listed.
+
+Templates (`.env.example`, `.env.sample`, `.env.template`, `.env.dist`,
+`env.example`, `example.env` and the like) are not opened either. They are
+reported as a warning, so check by hand that they hold placeholders only.
+
+The names decide. A secret kept in a file with another name is treated as an
+ordinary file, and a hard link to an environment file is not recognised.
 
 ## What it runs, reads and writes
 
 Everything runs on your computer and nothing is sent anywhere. These scripts
-import no network modules and install nothing.
+import no network modules and install nothing. The one outside program they
+run is Git, looked up by full path on your PATH and never inside the folder
+being checked.
 
 - **scripts/preflight.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
 - **scripts/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
+- **scripts/context.py:** reads files for the rules and records anything that could not be read.
 - **scripts/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
 - **scripts/rules_layout.py:** layout, manifest, name, README, licence, icon and file rules.
 - **scripts/rules_behaviour.py:** hooks, servers, launchers, installs, credentials, network and readable-code rules.
 - **scripts/rules_restricted.py:** files the directory accepts only from Verified organizations.
 - **scripts/rules_config.py:** hook file, server environment, tool-approval and manifest field rules.
+- **scripts/rules_inputs.py:** rules for environment files and for configuration files that can't be used.
+- **scripts/configs.py:** loads the hook, MCP and LSP configuration files and says what is wrong with them.
+- **scripts/redact.py:** masks anything that looks like a credential before it reaches a report or an error message.
 - **scripts/images.py:** reads image sizes and checks that images are whole files.
 - **scripts/report.py:** writes the Markdown, text or JSON report.
 - **scripts/fixcopy.py:** writes the fixed copy to a new folder.
 - **scripts/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.
 
 The report masks anything that looks like a credential: it shows only the first
-four characters and the length.
+four characters and the length. Masking works by shape and by the word or flag
+before a value, so read a report before you share it.
 
 ## What the fixed copy changes
 
 The copy goes to a folder that must not exist yet, outside the plugin. It only
 makes changes that can't alter what the plugin does: it leaves out macOS and
-Windows system files and links, removes export and filter lines from
+Windows system files, links and environment files (without opening them), removes export and filter lines from
 `.gitattributes`, moves a top-level `bin/` folder to `scripts/` and updates
 `${CLAUDE_PLUGIN_ROOT}/bin/` paths, copies a square icon to `.claude-plugin/` (pointing
 an existing icon field at it), and removes a hooks entry that names `hooks/hooks.json`. Everything else
@@ -97,8 +142,11 @@ only environment variables that are sent or passed to a server.
 SubmitReady itself is made of Python scripts, so only a Verified organization can
 publish it.
 
-Two checks are house rules rather than directory rules: a square listing icon,
-and a README line for every script.
+Some checks are house rules rather than directory rules: a square listing icon,
+a README line for every script, environment files (L31) and configuration files
+that can't be used (L32). L32 covers `hooks/hooks.json`, `.mcp.json`,
+`.lsp.json` and the files `plugin.json` names under `hooks`, `mcpServers` and
+`lspServers`. Paths to skills, commands and agents are not looked up.
 
 SubmitReady is a local copy of the directory's checks, not a replacement for
 them. The portal's Validate button has the final word, and the security scan
diff --git a/scripts/configs.py b/scripts/configs.py
new file mode 100644
index 0000000..adf1b04
--- /dev/null
+++ b/scripts/configs.py
@@ -0,0 +1,159 @@
+"""The configuration files a plugin loads, and what is wrong with them. Standard library only.
+
+Looks at hooks/hooks.json, .mcp.json, .lsp.json and whatever plugin.json names under hooks,
+mcpServers and lspServers. Each problem is found once, however many rules depend on the file.
+Skills, commands, agents and other component paths are not looked at here.
+"""
+import posixpath
+import re
+
+import layout
+
+MANIFEST = ".claude-plugin/plugin.json"
+KEYS = ("hooks", "mcpServers", "lspServers")
+DEFAULTS = {"hooks": "hooks/hooks.json", "mcpServers": ".mcp.json", "lspServers": ".lsp.json"}
+BUNDLES = (".mcpb", ".dxt")
+
+
+class Problem:
+    def __init__(self, key, path, state, reason, report):
+        self.keys = {key}
+        self.path = path
+        self.state = state  # missing, unreadable, unsupported, excluded or invalid
+        self.reason = reason
+        self.report = report  # False when another rule already reports it
+
+
+def normalize(value):
+    """A manifest path as the plugin's file list spells it, or None if it leaves the plugin."""
+    path = posixpath.normpath(value.replace("\\", "/"))
+    if path.startswith("/") or path == ".." or path.startswith("../") or re.match(r"^[A-Za-z]:", path):
+        return None
+    return path
+
+
+def _events_error(events):
+    for groups in events.values():
+        if not isinstance(groups, list):
+            return "has a hook event whose value is not a list"
+        for group in groups:
+            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
+                return "has a hook group without a hooks list"
+            if not all(isinstance(h, dict) for h in group["hooks"]):
+                return "has a hook that is not an object"
+    return None
+
+
+def shape_error(key, value):
+    """What is wrong with the shape of a configuration file's content, or None."""
+    if not isinstance(value, dict):
+        return "is not a JSON object"
+    if key == "hooks":
+        events = value.get("hooks")
+        if not isinstance(events, dict):
+            if isinstance(value.get("modules"), list):
+                return None
+            return "has no hooks object"
+        return _events_error(events)
+    if key == "mcpServers" and not isinstance(value.get("mcpServers", value), dict):
+        return "has an mcpServers value that is not an object"
+    return None
+
+
+class _Finder:
+    def __init__(self, ctx):
+        self.ctx = ctx
+        self.found = {}
+
+    def add(self, key, path, state, reason, report):
+        if path in self.found:
+            self.found[path].keys.add(key)
+        else:
+            self.found[path] = Problem(key, path, state, reason, report)
+
+    def read(self, key, path, is_default):
+        """Check one configuration file."""
+        ctx = self.ctx
+        data = ctx.data(path)
+        if data is None:
+            state = ctx.state(path)
+            # Environment files, links and unreadable files are reported elsewhere.
+            report = state == "missing"
+            if state == "missing":
+                reason = "is not in the plugin folder, or git ignores it"
+                ctx.problem(path, state, reason)
+            else:
+                reason = "could not be inspected (%s)" % state
+            self.add(key, path, state, reason, report)
+            return
+        value, error = ctx.json_file(path)
+        # hooks.json has its own rule, B18, and .mcp.json has B05.
+        own_rule = is_default and key in ("hooks", "mcpServers")
+        if error is not None:
+            reason = "is not valid JSON: %s" % error
+            ctx.problem(path, "invalid", reason)
+            self.add(key, path, "invalid", reason, not own_rule)
+            return
+        error = shape_error(key, value)
+        if error is not None:
+            top_level = not isinstance(value, dict) or (key == "hooks" and not isinstance(value.get("hooks"), dict))
+            ctx.problem(path, "invalid", error)
+            self.add(key, path, "invalid", error, not (is_default and key == "hooks" and top_level))
+
+    def item(self, key, item):
+        """One entry of a manifest key: a path or an inline object."""
+        if isinstance(item, dict):
+            error = None
+            if key == "hooks":
+                events = item.get("hooks", item)
+                error = _events_error(events) if isinstance(events, dict) else "has no hooks object"
+            if error:
+                self.add(key, MANIFEST, "invalid", "%s %s" % (key, error), True)
+            return
+        if not isinstance(item, str):
+            self.add(key, MANIFEST, "invalid", "%s has a value of the wrong type" % key, True)
+            return
+        if key == "mcpServers" and item.lower().endswith(BUNDLES):
+            return  # a bundle; B06 reports it
+        path = normalize(item)
+        if path is None:
+            # L21 reports the path; the rules that depend on the file have still not seen it.
+            self.add(key, item, "unsupported", "is outside the plugin folder", False)
+            return
+        if path == DEFAULTS[key] and self.ctx.exists(path):
+            return
+        if layout.env_kind(path):
+            self.add(key, path, "excluded", "is an environment file, which is never opened", False)
+        elif not path.lower().endswith(".json"):
+            self.add(key, path, "unsupported", "is not a .json file, so it was not read", True)
+        else:
+            self.read(key, path, False)
+
+    def all(self):
+        for key, path in DEFAULTS.items():
+            if self.ctx.exists(path):
+                self.read(key, path, True)
+        manifest = self.ctx.manifest or {}
+        for key in KEYS:
+            raw = manifest.get(key)
+            if raw is None:
+                continue
+            for item in raw if isinstance(raw, list) else [raw]:
+                self.item(key, item)
+        return list(self.found.values())
+
+
+def problems(ctx):
+    """Every configuration problem in the plugin."""
+    ctx.manifest  # the running rule depends on plugin.json, whether or not the result is cached
+    if "config_problems" not in ctx.cache:
+        # mark() then charges each problem to the rules that depend on that kind of file.
+        ctx.cache["config_problems"] = ctx.quietly(_Finder(ctx).all)
+    return ctx.cache["config_problems"]
+
+
+def mark(ctx, key):
+    """Tell the engine that the running rule could not see all of this kind of configuration."""
+    for p in problems(ctx):
+        if key in p.keys:
+            ctx.incomplete("%s %s" % (p.path, p.reason))
diff --git a/scripts/context.py b/scripts/context.py
new file mode 100644
index 0000000..bf7011f
--- /dev/null
+++ b/scripts/context.py
@@ -0,0 +1,175 @@
+"""What a rule may read, and what it could not. Standard library only."""
+import json
+
+import layout
+
+
+class Context:
+    """Everything a rule may look at. Reading through it never changes the plugin.
+
+    A file that could not be read is remembered, and so is every rule that asked for it.
+    """
+
+    def __init__(self, lay, options):
+        self.layout = lay
+        self.root = lay.root
+        self.files = lay.files
+        self.options = options
+        self.cache = {}
+        self.problems = {}  # (path, state) -> reason
+        self._listed = set(lay.files)
+        self._loaded = {}
+        self._reasons = None
+        self._manifest = None
+
+    # -------------------------------------------------- what the running rule could not see
+
+    def begin(self):
+        self._reasons = []
+
+    def end(self):
+        reasons, self._reasons = self._reasons, None
+        return reasons
+
+    def incomplete(self, reason):
+        """The running rule could not check everything it should."""
+        if self._reasons is not None and reason not in self._reasons:
+            self._reasons.append(reason)
+
+    def quietly(self, work):
+        """Run work shared between rules without charging it to the running one."""
+        reasons, self._reasons = self._reasons, None
+        try:
+            return work()
+        finally:
+            self._reasons = reasons
+
+    def problem(self, path, state, reason):
+        self.problems.setdefault((path, state), reason)
+
+    # -------------------------------------------------- files
+
+    def _load(self, rel):
+        """(bytes or None, state, reason). state is ok, excluded, missing, unsupported or unreadable."""
+        if rel not in self._loaded:
+            if layout.env_kind(rel):
+                result = None, "excluded", "it is an environment file, which is never opened"
+            elif rel not in self._listed:
+                result = None, "missing", "it is not in the plugin"
+            elif rel in self.layout.links:
+                result = None, "unsupported", "it is a link, which is not followed"
+            else:
+                try:
+                    data = layout.read_bytes(self.root, rel)
+                except OSError:
+                    result = None, "unreadable", "it could not be opened"
+                else:
+                    if data is None:
+                        result = None, "unsupported", "it is not a regular file inside the plugin"
+                    else:
+                        result = data, "ok", None
+            self._loaded[rel] = result
+        return self._loaded[rel]
+
+    def state(self, rel):
+        return self._load(rel)[1]
+
+    def data(self, rel):
+        """The file's bytes, or None. Only a file that should have been readable makes a check incomplete."""
+        data, state, reason = self._load(rel)
+        if state == "unreadable" or (state == "unsupported" and rel not in self.layout.links):
+            self.problem(rel, state, reason)
+            self.incomplete("could not read %s: %s" % (rel, reason))
+        elif state == "excluded" and rel in self._listed:
+            self.problem(rel, state, reason)
+        return data
+
+    def required(self, rel):
+        """Like data(), for a file a check depends on: any reason for not reading it counts."""
+        data = self.data(rel)
+        if data is None:
+            state, reason = self._load(rel)[1:]
+            self.problem(rel, state, reason)
+            self.incomplete("could not inspect %s: %s" % (rel, reason))
+        return data
+
+    def is_text(self, rel):
+        data = self.data(rel)
+        if data is None:
+            return False
+        chunk = data[:8192]
+        if b"\0" in chunk:
+            return False
+        try:
+            chunk.decode("utf-8")
+        except UnicodeDecodeError as exc:
+            return exc.start >= len(chunk) - 3 and len(data) > 8192
+        return True
+
+    def text(self, rel):
+        """The file as text, or None if it can't be read or is binary."""
+        if not self.is_text(rel):
+            return None
+        return self.data(rel).decode("utf-8", "replace")
+
+    def size(self, rel):
+        try:
+            return layout.file_size(self.root, rel)
+        except OSError:
+            self.problem(rel, "unreadable", "its size could not be read")
+            self.incomplete("could not read the size of %s" % rel)
+            return 0
+
+    def exists(self, rel):
+        return rel in self._listed
+
+    # -------------------------------------------------- JSON
+
+    def _parse(self, data):
+        """(value, error)."""
+        try:
+            return json.loads(data.decode("utf-8")), None
+        except RecursionError:
+            return None, "it is nested too deeply to read"
+        except (UnicodeDecodeError, ValueError) as exc:
+            return None, str(exc)
+
+    def _read_manifest(self):
+        """(value or None, state, error) for plugin.json."""
+        if self._manifest is None:
+            data, state, reason = self._load(".claude-plugin/plugin.json")
+            if data is None:
+                self._manifest = None, state, "missing" if state == "missing" else reason
+            else:
+                value, error = self._parse(data)
+                if error is None and not isinstance(value, dict):
+                    error = "plugin.json is not a JSON object"
+                self._manifest = (value, "ok", None) if error is None else (None, "invalid", error)
+        value, state, error = self._manifest
+        if state not in ("ok", "missing", "invalid"):
+            self.problem(".claude-plugin/plugin.json", state, error)
+            self.incomplete("could not read plugin.json: %s" % error)
+        return self._manifest
+
+    @property
+    def manifest(self):
+        """plugin.json as a dict, or None. A rule that asks for it and gets None has not been checked."""
+        value, state, _ = self._read_manifest()
+        if value is None:
+            self.incomplete("plugin.json is %s" % state)
+        return value
+
+    @property
+    def manifest_error(self):
+        return self._read_manifest()[2]
+
+    @property
+    def manifest_state(self):
+        return self._read_manifest()[1]
+
+    def json_file(self, rel):
+        """(value, error) for a JSON file a check depends on."""
+        data = self.required(rel)
+        if data is None:
+            return None, self.state(rel)
+        return self._parse(data)
diff --git a/scripts/engine.py b/scripts/engine.py
index f835b96..94dd87b 100644
--- a/scripts/engine.py
+++ b/scripts/engine.py
@@ -2,13 +2,20 @@
 
 A rule has an id, a title, a default result, the page it comes from, the
 date that page was read, and a fix step. Its check function looks at a
-Context and yields findings. The engine runs every registered rule and
-sorts the findings from most to least serious.
+Context and yields findings. The engine runs every registered rule, gives
+each one a status, and sorts the findings from most to least serious.
+
+A status says how far a check ran; a finding's result says how serious the
+problem is. A check that crashed or could not read what it needs is never
+counted as passed.
 """
-import json
+import os
 import re
+import traceback
 
 import layout
+from context import Context
+from redact import mask, redact  # noqa: F401  (rules import mask from here)
 
 CHECKED = "2026-12-31"
 
@@ -23,6 +30,9 @@ LABELS = {
     "note": "Note",
 }
 RANK = {s: i for i, s in enumerate(SEVERITIES)}
+# Every rule that runs ends with exactly one of these. No rule is "manual" yet.
+STATUSES = ("passed", "failed", "not_applicable", "not_checked", "error", "manual")
+INCOMPLETE = ("not_checked", "error")
 
 SRC_CHECKLIST = "https://claude.com/docs/plugins/pre-submission-checklist"
 SRC_MANIFEST = "https://code.claude.com/docs/en/plugins/manifest-reference"
@@ -34,7 +44,7 @@ SRC_VALIDATE = "developer portal Validate report"
 
 
 class Rule:
-    def __init__(self, rule_id, title, severity, source, fix, check, checked=CHECKED):
+    def __init__(self, rule_id, title, severity, source, fix, check, checked=CHECKED, applies=None):
         if severity not in RANK:
             raise ValueError("unknown result %r for rule %s" % (severity, rule_id))
         self.id = rule_id
@@ -44,6 +54,7 @@ class Rule:
         self.fix = fix
         self.check = check
         self.checked = checked
+        self.applies = applies
 
 
 class Finding:
@@ -70,12 +81,15 @@ class Finding:
 REGISTRY = {}
 
 
-def rule(rule_id, title, severity, source, fix):
-    """Decorator that registers a check function as a rule."""
+def rule(rule_id, title, severity, source, fix, applies=None):
+    """Decorator that registers a check function as a rule.
+
+    applies, if given, takes the Context and says whether the rule has anything to look at.
+    """
     def wrap(func):
         if rule_id in REGISTRY:
             raise ValueError("rule %s is registered twice" % rule_id)
-        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func)
+        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func, applies=applies)
         return func
     return wrap
 
@@ -86,109 +100,56 @@ class Options:
         self.verified = verified
 
 
-class Context:
-    """Everything a rule may look at. Reading through it never changes the plugin."""
-
-    def __init__(self, lay, options):
-        self.layout = lay
-        self.root = lay.root
-        self.files = lay.files
-        self.options = options
-        self._bytes = {}
-        self._manifest = None
-        self._manifest_error = None
-        self._manifest_read = False
-
-    def data(self, rel):
-        if rel not in self._bytes:
-            try:
-                self._bytes[rel] = layout.read_bytes(self.root, rel)
-            except OSError:
-                self._bytes[rel] = None
-        return self._bytes[rel]
-
-    def is_text(self, rel):
-        data = self.data(rel)
-        if data is None:
-            return False
-        chunk = data[:8192]
-        if b"\0" in chunk:
-            return False
-        try:
-            chunk.decode("utf-8")
-        except UnicodeDecodeError as exc:
-            return exc.start >= len(chunk) - 3 and len(data) > 8192
-        return True
-
-    def text(self, rel):
-        """The file as text, or None if it is a link, missing or binary."""
-        if not self.is_text(rel):
-            return None
-        return self.data(rel).decode("utf-8", "replace")
-
-    def size(self, rel):
-        try:
-            return layout.file_size(self.root, rel)
-        except OSError:
-            return 0
-
-    def exists(self, rel):
-        return rel in self.files
-
-    @property
-    def manifest(self):
-        """plugin.json as a dict, or None if missing or unreadable (see manifest_error)."""
-        if not self._manifest_read:
-            self._manifest_read = True
-            raw = self.data(".claude-plugin/plugin.json")
-            if raw is None:
-                self._manifest_error = "missing"
-            else:
-                try:
-                    value = json.loads(raw.decode("utf-8"))
-                    if isinstance(value, dict):
-                        self._manifest = value
-                    else:
-                        self._manifest_error = "plugin.json is not a JSON object"
-                except (UnicodeDecodeError, ValueError) as exc:
-                    self._manifest_error = str(exc)
-        return self._manifest
-
-    @property
-    def manifest_error(self):
-        self.manifest
-        return self._manifest_error
-
-    def json_file(self, rel):
-        """(value, error) for a JSON file in the plugin."""
-        raw = self.data(rel)
-        if raw is None:
-            return None, "missing"
-        try:
-            return json.loads(raw.decode("utf-8")), None
-        except (UnicodeDecodeError, ValueError) as exc:
-            return None, str(exc)
-
-
 class Result:
-    def __init__(self, root, findings, file_count, rules_run):
+    def __init__(self, root, findings, file_count, rules_run, checks=(), problems=()):
         self.root = root
         self.findings = findings
         self.file_count = file_count
         self.rules_run = rules_run
+        self.checks = list(checks)
+        self.problems = list(problems)
 
     def worst(self):
         return self.findings[0].severity if self.findings else None
 
+    def incomplete(self):
+        return [c for c in self.checks if c["status"] in INCOMPLETE]
+
+    def unreadable(self):
+        return [p for p in self.problems if p["state"] == "unreadable"]
+
+    def carry_over(self, original, left_out=()):
+        """Keep what was not checked in the original: a copy made from it can't make that good."""
+        have = {p["path"] for p in self.unreadable()}
+        for path in [p["path"] for p in original.unreadable()] + list(left_out):
+            if path not in have:
+                have.add(path)
+                self.problems.append({"path": path, "state": "unreadable", "reason": "left out of the fixed copy"})
+        missed = {c["rule"]: c for c in original.incomplete()}
+        for check in self.checks:
+            before = missed.get(check["rule"])
+            if before and check["status"] not in INCOMPLETE:
+                check["status"] = before["status"]
+                check["reason"] = "in the original: %s" % before["reason"]
+
     def exit_code(self):
-        """0 nothing blocks or holds, 1 a hold, 2 something blocks, stops or will be refused."""
+        """2 something blocks, stops or will be refused; else 1 a hold; else 4 incomplete; else 0."""
         worst = self.worst()
         if worst in ("stops", "block", "refused"):
             return 2
         if worst == "hold":
             return 1
+        if self.incomplete() or self.unreadable():
+            return 4
         return 0
 
+    def check_counts(self):
+        counts = {s: 0 for s in STATUSES}
+        for check in self.checks:
+            counts[check["status"]] += 1
+        counts["total"] = len(self.checks)
+        return counts
+
     def as_dict(self):
         return {
             "plugin": self.root,
@@ -196,9 +157,69 @@ class Result:
             "rules": self.rules_run,
             "checked": CHECKED,
             "findings": [f.as_dict() for f in self.findings],
+            "exit_code": self.exit_code(),
+            "check_counts": self.check_counts(),
+            "checks": self.checks,
+            "problems": self.problems,
         }
 
 
+def where(exc):
+    """The kind of error and the line it came from. The message is left out: it can repeat file content."""
+    frames = traceback.extract_tb(exc.__traceback__)
+    if not frames:
+        return type(exc).__name__
+    return "%s at %s line %d" % (type(exc).__name__, os.path.basename(frames[-1].filename), frames[-1].lineno)
+
+
+class UnknownResult(ValueError):
+    """A rule used a result word that does not exist: a mistake in the rule, not in the plugin."""
+
+
+def _finding(r, item):
+    if isinstance(item, str):
+        item = (item,)
+    detail = item[0]
+    path = item[1] if len(item) > 1 else None
+    severity = item[2] if len(item) > 2 and item[2] else r.severity
+    if severity not in RANK:
+        raise UnknownResult("rule %s gave unknown result %r" % (r.id, severity))
+    return Finding(r, severity, redact(path), redact(str(detail)))
+
+
+def _run_rule(ctx, r):
+    """(findings, status, reason) for one rule."""
+    ctx.begin()
+    for path, reason in ctx.layout.unreadable:
+        ctx.incomplete("could not list %s" % path)
+    found, crashed, applies = [], None, True
+    try:
+        if r.applies is not None and not r.applies(ctx):
+            applies = False
+        else:
+            # One at a time, so findings made before a crash are kept.
+            for item in r.check(ctx) or ():
+                found.append(_finding(r, item))
+    except UnknownResult:
+        ctx.end()
+        raise
+    except Exception as exc:  # a rule that trips on an odd plugin must not hide the other findings
+        crashed = where(exc)
+        found.append(Finding(r, "warning", None,
+                             "this rule could not finish (%s); check this part by hand" % crashed))
+    reasons = ctx.end()
+    if crashed:
+        return found, "error", crashed
+    if reasons:
+        shown = "; ".join(reasons[:3]) + (" and %d more" % (len(reasons) - 3) if len(reasons) > 3 else "")
+        return found, "not_checked", redact(shown)
+    if not applies:
+        return found, "not_applicable", None
+    if any(f.severity != "note" for f in found):
+        return found, "failed", None
+    return found, "passed", None
+
+
 def run(root, options=None, rules=None):
     options = options or Options()
     lay = layout.read_layout(root)
@@ -206,29 +227,22 @@ def run(root, options=None, rules=None):
     if rules is None:
         rules = REGISTRY.values()
     chosen = sorted(rules, key=lambda r: r.id)
-    findings = []
+    findings, checks = [], []
     seen = set()
     for r in chosen:
-        try:
-            items = list(r.check(ctx) or ())
-        except Exception as exc:  # a rule that trips on an odd plugin must not hide the other findings
-            items = [("this rule could not finish (%s: %s); check this part by hand" % (type(exc).__name__, exc),
-                      None, "warning")]
-        for item in items:
-            if isinstance(item, str):
-                item = (item,)
-            detail = item[0]
-            path = item[1] if len(item) > 1 else None
-            severity = item[2] if len(item) > 2 and item[2] else r.severity
-            if severity not in RANK:
-                raise ValueError("rule %s gave unknown result %r" % (r.id, severity))
-            key = (r.id, path, detail)
-            if key in seen:
-                continue
-            seen.add(key)
-            findings.append(Finding(r, severity, path, detail))
+        found, status, reason = _run_rule(ctx, r)
+        checks.append({"rule": r.id, "status": status, "reason": reason})
+        for f in found:
+            key = (r.id, f.path, f.detail)
+            if key not in seen:
+                seen.add(key)
+                findings.append(f)
     findings.sort(key=lambda f: (RANK[f.severity], f.rule.id, f.path or ""))
-    return Result(lay.root, findings, len(lay.files), len(chosen))
+    for path, reason in lay.unreadable:
+        ctx.problem(path, "unreadable", reason)
+    problems = [{"path": redact(path), "state": state, "reason": redact(reason)}
+                for (path, state), reason in sorted(ctx.problems.items())]
+    return Result(lay.root, findings, len(lay.files), len(chosen), checks, problems)
 
 
 # Small helpers shared by rule modules.
@@ -246,10 +260,3 @@ def code_parts(md):
     spans = re.findall(r"`([^`\n]*)`", rest)
     bang = re.findall(r"!`([^`\n]*)`", md)
     return "\n".join(blocks + spans + bang)
-
-
-def mask(secret):
-    """Show only enough of a secret to find it again."""
-    if len(secret) <= 8:
-        return "*" * len(secret)
-    return "%s...%s (%d characters)" % (secret[:4], "*" * 4, len(secret))
diff --git a/scripts/fixcopy.py b/scripts/fixcopy.py
index 65a7a68..3d738cd 100644
--- a/scripts/fixcopy.py
+++ b/scripts/fixcopy.py
@@ -3,6 +3,7 @@
 Only fixes that can't change what the plugin does are made:
 - macOS and Windows system files are left out;
 - symbolic links and submodules are left out (and reported);
+- environment files are left out without being opened;
 - export-ignore, export-subst and filter lines are removed from .gitattributes;
 - a top-level bin/ folder moves to scripts/, and ${CLAUDE_PLUGIN_ROOT}/bin/ paths are updated;
 - the icon is copied to .claude-plugin/, an existing icon field is pointed at it, and plugin.json loses a
@@ -41,6 +42,13 @@ def _clean_gitattributes(data):
     return "".join(out).encode("utf-8"), removed
 
 
+def _read(root, rel):
+    try:
+        return layout.read_bytes(root, rel)
+    except OSError:
+        return None
+
+
 def plan(root):
     """Return (entries, changes, manifest) where entries maps new relative path -> (source rel, bytes or None)."""
     lay = layout.read_layout(root)
@@ -48,7 +56,16 @@ def plan(root):
     entries = {}
     files = lay.files
     has_bin = any(f.startswith("bin/") for f in files)
+    left = set()
+    for path, _ in lay.unreadable:
+        changes.append("left out %s; it could not be listed" % path)
     for rel in files:
+        if layout.env_kind(rel):
+            top = layout.env_root(rel)
+            if top not in left:
+                left.add(top)
+                changes.append("left out %s; environment files are never opened or copied" % top)
+            continue
         if _is_system(rel):
             changes.append("left out the system file %s" % rel)
             continue
@@ -70,7 +87,7 @@ def plan(root):
     # .gitattributes
     for target, (src, _) in list(entries.items()):
         if target.split("/")[-1] == ".gitattributes":
-            data = layout.read_bytes(root, src)
+            data = _read(root, src)
             if data is None:
                 continue
             new, removed = _clean_gitattributes(data)
@@ -85,7 +102,7 @@ def plan(root):
             for target, (src, data) in list(entries.items()):
                 if os.path.splitext(target)[1].lower() not in TEXT_EXT and target != ".claude-plugin/plugin.json":
                     continue
-                raw = data if data is not None else layout.read_bytes(root, src)
+                raw = data if data is not None else _read(root, src)
                 if raw is None or b"\0" in raw[:8192]:
                     continue
                 txt = raw.decode("utf-8", "replace")
@@ -99,7 +116,7 @@ def plan(root):
     mpath = ".claude-plugin/plugin.json"
     if mpath in entries:
         src, data = entries[mpath]
-        raw = data if data is not None else layout.read_bytes(root, src)
+        raw = data if data is not None else _read(root, src)
         try:
             manifest = json.loads(raw.decode("utf-8")) if raw is not None else None
         except (UnicodeDecodeError, ValueError):
@@ -118,7 +135,7 @@ def plan(root):
             for cand in candidates:
                 if cand not in entries:
                     continue
-                img = layout.read_bytes(root, entries[cand][0])
+                img = _read(root, entries[cand][0])
                 dims = images.size(img or b"")
                 if not (dims and dims[0] == dims[1] and images.is_complete(img)):
                     continue
@@ -129,7 +146,7 @@ def plan(root):
                     entries[wanted] = (entries[cand][0], None)
                     changes.append("copied %s to %s" % (cand, wanted))
                     target = wanted
-                elif layout.read_bytes(root, entries[wanted][0]) == img:
+                elif _read(root, entries[wanted][0]) == img:
                     target = wanted
                 if value and value != "./" + target:
                     manifest["icon"] = "./" + target
@@ -155,17 +172,22 @@ def plan(root):
     return entries, changes, manifest
 
 
-def write_copy(root, dest):
-    """Write the fixed copy to dest, a folder that must not exist yet. Returns the list of changes."""
+def write_copy(root, dest, skipped=None):
+    """Write the fixed copy to dest, a folder that must not exist yet. Returns the list of changes.
+
+    The path of each file that could not be read, and so is not in the copy, is added to skipped.
+    """
     root = os.path.abspath(root)
     entries, changes, _ = plan(root)
     dest = safe_write.make_new_folder(dest, read_only=[root])
     for target in sorted(entries):
         src, data = entries[target]
         if data is None:
-            data = layout.read_bytes(root, src)
+            data = _read(root, src)
             if data is None:
                 changes.append("could not read %s; left it out" % src)
+                if skipped is not None:
+                    skipped.append(src)
                 continue
         folder = os.path.dirname(target)
         if folder:
diff --git a/scripts/layout.py b/scripts/layout.py
index 8a729e8..4c5bdc5 100644
--- a/scripts/layout.py
+++ b/scripts/layout.py
@@ -2,48 +2,118 @@
 
 Finds the plugin folder (the one that holds .claude-plugin/plugin.json),
 lists the files the directory would read, and reads them without following
-symbolic links out of the folder.
+symbolic links or junctions out of the folder. Environment files are listed
+by name and never opened.
 """
 import os
+import re
+import stat
 import subprocess
 
+import safe_write
+
 MANIFEST = os.path.join(".claude-plugin", "plugin.json")
 SKIP_DIRS = {".git"}
-# Git settings that could make git run a program while it lists files.
-SAFE_GIT = ["-c", "core.fsmonitor=", "-c", "core.untrackedCache=false", "-c", "protocol.allow=never"]
+# Git settings that could make git run a program or fetch something while it lists files.
+SAFE_GIT = ["-c", "core.fsmonitor=", "-c", "core.untrackedCache=false", "-c", "protocol.allow=never",
+            "-c", "core.hooksPath=" + os.devnull]
+
+ENV_NAMES = {".env", ".envrc", ".dev.vars", ".flaskenv"}
+ENV_TEMPLATE_SUFFIXES = (".example", ".sample", ".template", ".dist")
+ENV_TEMPLATE_NAMES = {"example.env", "sample.env", "template.env", "env.example", "env.sample",
+                      "env.template", "env.dist"}
+
+
+def _is_env(name):
+    return name in ENV_NAMES or name.startswith((".env.", ".dev.vars.")) or name.endswith(".env")
+
+
+def _env_part(part):
+    part = part.lower().rstrip(" .")  # Windows ignores trailing dots and spaces
+    if part in ENV_TEMPLATE_NAMES:
+        return "template"
+    for suffix in ENV_TEMPLATE_SUFFIXES:
+        if part.endswith(suffix) and _is_env(part[:-len(suffix)]):
+            return "template"
+    return "secret" if _is_env(part) else None
+
+
+def env_kind(rel):
+    """"secret" or "template" for an environment file or anything in an environment folder, else None.
+
+    Decided from the name alone. Neither kind is ever opened.
+    """
+    parts = rel.replace("\\", "/").split("/")
+    if any(_env_part(p) == "secret" for p in parts[:-1]):
+        return "secret"
+    return _env_part(parts[-1])
+
+
+def env_root(rel):
+    """The shortest part of rel that makes it an environment file, so a folder is reported once."""
+    parts = rel.replace("\\", "/").split("/")
+    for i, part in enumerate(parts):
+        if _env_part(part) == "secret":
+            return "/".join(parts[:i + 1])
+    return rel
+
+
+def is_junction(path):
+    try:
+        tag = getattr(os.lstat(path), "st_reparse_tag", 0)
+    except OSError:
+        return False
+    return bool(tag) and tag == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)
+
+
+def is_link(path):
+    """True for a symbolic link or a Windows junction."""
+    return os.path.islink(path) or is_junction(path)
 
 
 class Layout:
     """What is in a plugin folder.
 
     root        absolute path of the plugin folder
-    files       relative POSIX paths of every file entry, symbolic links included
-    links       the entries in files that are symbolic links
+    files       relative POSIX paths of every file entry, links included
+    links       the entries in files that are symbolic links or junctions
     submodules  paths of Git submodules (gitlinks)
     repo_root   the Git work tree that holds the plugin, or None
     from_git    True when the list came from git (ignored files left out)
+    unreadable  (path, reason) for each folder or entry that could not be listed
+    git_unused  True for a Git checkout that git could not list, so Git-only facts are unknown
     """
 
-    def __init__(self, root, files, links, submodules, repo_root, from_git):
+    def __init__(self, root, files, links, submodules, repo_root, from_git, unreadable=(), git_unused=False):
         self.root = root
         self.files = files
         self.links = links
         self.submodules = submodules
         self.repo_root = repo_root
         self.from_git = from_git
+        self.unreadable = list(unreadable)
+        self.git_unused = git_unused
+
 
+def find_plugins(path, depth=3, failed=None):
+    """Return every folder at or below path (up to depth levels) that holds .claude-plugin/plugin.json.
 
-def find_plugins(path, depth=3):
-    """Return every folder at or below path (up to depth levels) that holds .claude-plugin/plugin.json."""
+    Folders that could not be listed are added to failed.
+    """
     path = os.path.abspath(path)
     found = []
-    for dirpath, dirnames, _ in os.walk(path, followlinks=False):
+
+    def onerror(error):
+        if failed is not None:
+            failed.append(os.path.relpath(error.filename or path, path))
+
+    for dirpath, dirnames, _ in os.walk(path, followlinks=False, onerror=onerror):
         rel = os.path.relpath(dirpath, path)
         level = 0 if rel == "." else rel.count(os.sep) + 1
         dirnames[:] = sorted(d for d in dirnames
                              if d not in SKIP_DIRS and d != "node_modules"
-                             and not os.path.islink(os.path.join(dirpath, d)))
-        if os.path.isfile(os.path.join(dirpath, MANIFEST)) and not os.path.islink(os.path.join(dirpath, ".claude-plugin")):
+                             and not is_link(os.path.join(dirpath, d)))
+        if os.path.isfile(os.path.join(dirpath, MANIFEST)) and not is_link(os.path.join(dirpath, ".claude-plugin")):
             found.append(dirpath)
             dirnames[:] = []
         if level >= depth:
@@ -51,22 +121,63 @@ def find_plugins(path, depth=3):
     return found
 
 
-def _git(args, cwd):
-    return subprocess.run(["git"] + SAFE_GIT + args, cwd=cwd, stdout=subprocess.PIPE,
-                          stderr=subprocess.DEVNULL, check=True, timeout=60).stdout
+def find_git(avoid):
+    """The git program on PATH as a full path, or None.
+
+    Only absolute PATH entries outside avoid count. Starting "git" by name would let
+    Windows, or a relative PATH entry, run a program from the folder being checked.
+    """
+    name = "git.exe" if os.name == "nt" else "git"
+    for entry in os.environ.get("PATH", "").split(os.pathsep):
+        entry = entry.strip('"')
+        if not os.path.isabs(entry) or safe_write.is_below(entry, avoid):
+            continue
+        full = os.path.join(entry, name)
+        if os.path.isfile(full) and os.access(full, os.X_OK):
+            return full
+    return None
+
+
+def _git_env():
+    """The caller's environment without the variables that point git at another repository."""
+    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or k.upper() == "GIT_EXEC_PATH"}
+    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
+    return env
+
+
+def run_git(args, cwd):
+    """(output, error text) of a git command that only reads."""
+    git = find_git(cwd)
+    if git is None:
+        raise OSError("git was not found")
+    done = subprocess.run([git] + SAFE_GIT + args, cwd=cwd, env=_git_env(), stdout=subprocess.PIPE,
+                          stderr=subprocess.PIPE, check=True, timeout=60)
+    return done.stdout.decode("utf-8", "replace"), done.stderr.decode("utf-8", "replace")
 
 
 def git_top(root):
     try:
-        out = _git(["rev-parse", "--show-toplevel"], root).decode("utf-8", "replace").strip()
+        out = run_git(["rev-parse", "--show-toplevel"], root)[0].strip()
     except (OSError, subprocess.SubprocessError):
         return None
     return out or None
 
 
+def _first_link(root, name, seen):
+    """The first folder on the way to name that is a link or junction, or None."""
+    parts = name.split("/")
+    for i in range(1, len(parts)):
+        prefix = "/".join(parts[:i])
+        if prefix not in seen:
+            seen[prefix] = is_link(os.path.join(root, prefix))
+        if seen[prefix]:
+            return prefix
+    return None
+
+
 def _from_git(root):
-    staged = _git(["ls-files", "-z", "--stage", "--", "."], root).decode("utf-8", "replace")
-    files, submodules = set(), set()
+    staged = run_git(["ls-files", "-z", "--stage", "--", "."], root)[0]
+    names, submodules = set(), set()
     for entry in staged.split("\0"):
         if not entry:
             continue
@@ -75,25 +186,46 @@ def _from_git(root):
         if mode == "160000":
             submodules.add(name)
             continue
-        files.add(name)
-    others = _git(["ls-files", "-z", "--others", "--exclude-standard", "--", "."], root).decode("utf-8", "replace")
-    files.update(n for n in others.split("\0") if n)
-    # Deleted but still staged files are not on disk; the commit would still hold them,
-    # but this check reads the working folder.
-    present = sorted(n for n in files if os.path.lexists(os.path.join(root, n)))
-    links = {n for n in present if os.path.islink(os.path.join(root, n))}
-    return present, links, sorted(submodules)
+        names.add(name)
+    others, warnings = run_git(["ls-files", "-z", "--others", "--exclude-standard", "--", "."], root)
+    names.update(n for n in others.split("\0") if n)
+    unreadable = {}
+    for folder in re.findall(r"could not open directory '(.+?)/?'", warnings):
+        unreadable[folder] = "the folder could not be listed"
+    present, seen = set(), {}
+    for name in names:
+        name = _first_link(root, name.rstrip("/"), seen) or name.rstrip("/")
+        # Deleted but still staged files are not on disk; the commit would still hold them,
+        # but this check reads the working folder.
+        try:
+            os.lstat(os.path.join(root, name))
+        except (FileNotFoundError, NotADirectoryError):
+            continue
+        except OSError:
+            unreadable[os.path.dirname(name) or name] = "the folder could not be listed"
+            continue
+        present.add(name)
+    present = sorted(present)
+    links = {n for n in present if is_link(os.path.join(root, n))}
+    return present, links, sorted(submodules), sorted(unreadable.items())
 
 
 def _from_walk(root):
-    files, links = [], set()
-    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
+    files, links, unreadable = [], set(), []
+
+    def failed(error):
+        rel = os.path.relpath(error.filename or root, root).replace(os.sep, "/")
+        if rel == ".":
+            raise error
+        unreadable.append((rel, "the folder could not be listed"))
+
+    for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=failed):
         keep = []
         for d in sorted(dirnames):
             if d in SKIP_DIRS:
                 continue
             full = os.path.join(dirpath, d)
-            if os.path.islink(full):
+            if is_link(full):
                 rel = os.path.relpath(full, root).replace(os.sep, "/")
                 files.append(rel)
                 links.add(rel)
@@ -104,9 +236,20 @@ def _from_walk(root):
             full = os.path.join(dirpath, name)
             rel = os.path.relpath(full, root).replace(os.sep, "/")
             files.append(rel)
-            if os.path.islink(full):
+            if is_link(full):
                 links.add(rel)
-    return sorted(files), links, []
+    return sorted(files), links, [], unreadable
+
+
+def _in_checkout(root):
+    """True if root or a folder above it holds .git."""
+    while True:
+        if os.path.exists(os.path.join(root, ".git")):
+            return True
+        parent = os.path.dirname(root)
+        if parent == root:
+            return False
+        root = parent
 
 
 def read_layout(root):
@@ -116,12 +259,12 @@ def read_layout(root):
     top = git_top(root)
     if top is not None:
         try:
-            files, links, subs = _from_git(root)
-            return Layout(root, files, links, subs, top, True)
+            files, links, subs, unreadable = _from_git(root)
+            return Layout(root, files, links, subs, top, True, unreadable)
         except (OSError, subprocess.SubprocessError):
             pass
-    files, links, subs = _from_walk(root)
-    return Layout(root, files, links, subs, None, False)
+    files, links, subs, unreadable = _from_walk(root)
+    return Layout(root, files, links, subs, None, False, unreadable, _in_checkout(root))
 
 
 def safe_path(root, rel):
@@ -130,7 +273,7 @@ def safe_path(root, rel):
     here = root
     for part in rel.split("/"):
         here = os.path.join(here, part)
-        if os.path.islink(here):
+        if is_link(here):
             return None
     real_root = os.path.realpath(root)
     real = os.path.realpath(full)
@@ -142,10 +285,18 @@ def safe_path(root, rel):
 
 
 def read_bytes(root, rel, limit=None):
-    """Read a file inside root, or return None for a link, a folder or a path that leaves root."""
+    """Read a file inside root.
+
+    Returns None for a link, a folder, a path that leaves root or an environment file.
+    """
+    if env_kind(rel) or (os.name == "nt" and ":" in rel):
+        return None
     full = safe_path(root, rel)
     if full is None:
         return None
+    # The name on disk can differ from the one asked for, such as a Windows short name.
+    if env_kind(os.path.relpath(os.path.realpath(full), os.path.realpath(root))):
+        return None
     flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
     fd = os.open(full, flags)
     with os.fdopen(fd, "rb") as fh:
diff --git a/scripts/preflight.py b/scripts/preflight.py
index 2ceec4a..ff7de1a 100644
--- a/scripts/preflight.py
+++ b/scripts/preflight.py
@@ -6,11 +6,13 @@ Standard library only; reads the plugin and never changes it.
     python3 scripts/preflight.py PLUGIN_FOLDER [--format md|text|json] [--out FILE] [--replace]
                                  [--verified] [--fix-to NEW_FOLDER] [--list-rules]
 
-Exit codes: 0 nothing blocks or holds, 1 a reviewer hold, 2 something blocks,
-stops validation or would be refused, 3 the folder could not be checked.
+Exit codes, the first that applies: 3 usage error or the folder could not be
+checked, 2 something blocks, stops validation or would be refused, 1 a reviewer
+hold, 4 incomplete (a check could not run to the end), 0 nothing of these.
 """
 import argparse
 import importlib
+import json
 import os
 import sys
 
@@ -22,8 +24,20 @@ if HERE not in sys.path:
 import engine  # noqa: E402
 import layout  # noqa: E402
 import safe_write  # noqa: E402
+from redact import redact  # noqa: E402
 
-RULE_MODULES = ("rules_layout", "rules_behaviour", "rules_restricted", "rules_config")
+RULE_MODULES = ("rules_layout", "rules_behaviour", "rules_restricted", "rules_config", "rules_inputs")
+
+
+class UsageError(Exception):
+    pass
+
+
+class _Parser(argparse.ArgumentParser):
+    def error(self, message):
+        # argparse would exit 2, which means "blocked" here.
+        self.print_usage(sys.stderr)
+        raise UsageError(message)
 
 
 def load_rules():
@@ -37,7 +51,10 @@ def pick_plugin(path):
     path = os.path.abspath(path)
     if os.path.isfile(os.path.join(path, layout.MANIFEST)):
         return path, None
-    found = layout.find_plugins(path)
+    failed = []
+    found = layout.find_plugins(path, failed=failed)
+    for folder in failed:
+        print("could not look for plugins in %s" % folder, file=sys.stderr)
     if len(found) == 1:
         return found[0], "found the plugin in %s" % os.path.relpath(found[0], path)
     if len(found) > 1:
@@ -46,8 +63,42 @@ def pick_plugin(path):
     return path, None
 
 
+def _emit(text):
+    try:
+        sys.stdout.write(text)
+    except UnicodeEncodeError:  # a console that cannot show a character in the plugin's name
+        sys.stdout.flush()
+        sys.stdout.buffer.write(text.encode("utf-8"))
+
+
+def _wants_json(argv):
+    return any(a == "--format=json" or (a == "--format" and argv[i + 1:i + 2] == ["json"])
+               for i, a in enumerate(argv))
+
+
+def _fail(message, argv):
+    """Report why nothing could be checked. Returns exit code 3."""
+    message = redact(message)
+    print(message, file=sys.stderr)
+    if _wants_json(argv):
+        _emit(json.dumps({"error": message, "exit_code": 3, "verdict": "Not checked: %s" % message}, indent=2) + "\n")
+    return 3
+
+
 def main(argv=None):
-    p = argparse.ArgumentParser(prog="preflight.py", description=__doc__.split("\n\n")[0])
+    argv = list(sys.argv[1:] if argv is None else argv)
+    try:
+        return _check(argv)
+    except UsageError as exc:
+        return _fail("usage error: %s" % exc, argv)
+    except (OSError, safe_write.RefusedWrite) as exc:
+        return _fail("error: %s" % exc, argv)
+    except Exception as exc:  # Python would exit 1, which means "held for review" here
+        return _fail("error: submitready failed (%s)" % engine.where(exc), argv)
+
+
+def _check(argv):
+    p = _Parser(prog="preflight.py", description=__doc__.split("\n\n")[0])
     p.add_argument("plugin", nargs="?", default=".", help="plugin folder, or a repository that holds one plugin")
     p.add_argument("--format", choices=("md", "text", "json"), default="md")
     p.add_argument("--out", help="write the report to this file instead of printing it")
@@ -68,38 +119,33 @@ def main(argv=None):
     try:
         root, note = pick_plugin(args.plugin)
     except ValueError as exc:
-        print(str(exc), file=sys.stderr)
-        return 3
+        return _fail(str(exc), argv)
     if note:
         print(note, file=sys.stderr)
 
     import report  # noqa: E402
     options = engine.Options(verified=args.verified)
     changes = None
-    try:
-        result = engine.run(root, options)
-        if args.fix_to:
-            import fixcopy  # noqa: E402
-            changes = fixcopy.write_copy(root, args.fix_to)
-            before = len(result.findings)
-            result = engine.run(os.path.abspath(args.fix_to), options)
-            changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
-                len(result.findings), "" if len(result.findings) == 1 else "s", before))
-    except (OSError, safe_write.RefusedWrite) as exc:
-        print("error: %s" % exc, file=sys.stderr)
-        return 3
+    result = engine.run(root, options)
+    if args.fix_to:
+        original = result
+        import fixcopy  # noqa: E402
+        skipped = []
+        changes = fixcopy.write_copy(root, args.fix_to, skipped)
+        before = len(result.findings)
+        result = engine.run(os.path.abspath(args.fix_to), options)
+        result.carry_over(original, [redact(s) for s in skipped])
+        changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
+            len(result.findings), "" if len(result.findings) == 1 else "s", before))
+        changes = [redact(c) for c in changes]
 
     ctx_manifest = engine.Context(layout.read_layout(result.root), options).manifest
     out = report.FORMATS[args.format](result, ctx_manifest, changes)
     if args.out:
-        try:
-            safe_write.write_text(args.out, out, read_only=[root], replace_ok=args.replace)
-        except (OSError, safe_write.RefusedWrite) as exc:
-            print("error: %s" % exc, file=sys.stderr)
-            return 3
+        safe_write.write_text(args.out, out, read_only=[root], replace_ok=args.replace)
         print("report written to %s" % os.path.abspath(args.out), file=sys.stderr)
     else:
-        sys.stdout.write(out)
+        _emit(out)
     return result.exit_code()
 
 
diff --git a/scripts/redact.py b/scripts/redact.py
new file mode 100644
index 0000000..bcb6d11
--- /dev/null
+++ b/scripts/redact.py
@@ -0,0 +1,56 @@
+"""Keep credentials out of reports and error messages. Standard library only.
+
+The engine passes every finding, reason and message through redact(). A rule that
+cuts text short calls it first, because half a token no longer matches a pattern.
+"""
+import re
+
+SECRET_PATTERNS = (
+    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
+    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
+    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
+    ("OpenAI API key", re.compile(r"\bsk-(proj-)?(?!ant-)[A-Za-z0-9_\-]{32,}")),
+    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{10,}")),
+    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
+    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
+    ("private key", re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"
+                               r"(\\n|\r?\n)[A-Za-z0-9+/=\r\n]{40,}")),
+)
+# Values that have no fixed shape, found by what stands before them. Group 2 is the value.
+_CONTEXT = (
+    re.compile(r"(?i)((?:api[_-]?key|access[_-]?key|secret|token|passwd|password|auth|signature)[\"']?\s*[=:]\s*[\"']?)"
+               r"([^\s\"'&$<>{}]{8,})"),
+    re.compile(r"(?i)(\b(?:bearer|basic)\s+)([A-Za-z0-9._~+/=\-]{12,})"),
+    re.compile(r"(://[^/\s:@\"']*:)([^/\s@\"']+)(?=@)"),
+    # A secret given after a flag with a space: --token VALUE. A following flag or variable is left alone.
+    re.compile(r"(?i)((?<![\w-])--?[\w-]*(?:token|secret|password|passwd|api[_-]?key|access[_-]?key|auth|apikey)[\w-]*"
+               r"\s+[\"']?)(?![-$\s\"'])([^\s\"'&<>{}]{4,})"),
+    re.compile(r"((?<![\w-])(?:-u|--user)\s*[\"']?[^\s:\"']+:)(?!\$)([^\s\"']{3,})"),
+    re.compile(r"(?i)(authorization\s*:\s*(?:(?:bearer|basic|token|apikey)\s+)?)(?!\$|bearer\b|basic\b|token\b|apikey\b)"
+               r"([^\s\"']{4,})"),
+)
+
+
+def mask(secret):
+    """Show only enough of a secret to find it again."""
+    if len(secret) <= 8:
+        return "*" * len(secret)
+    return "%s...%s (%d characters)" % (secret[:4], "*" * 4, len(secret))
+
+
+def _hide(match):
+    value = match.group(2)
+    if "...****" in value or set(value) <= {"*", "."}:  # already masked
+        return match.group(0)
+    return match.group(1) + mask(value)
+
+
+def redact(text):
+    """text with anything that looks like a credential masked."""
+    if not text:
+        return text
+    for _, pattern in SECRET_PATTERNS:
+        text = pattern.sub(lambda m: mask(m.group(0).splitlines()[0]), text)
+    for pattern in _CONTEXT:
+        text = pattern.sub(_hide, text)
+    return text
diff --git a/scripts/report.py b/scripts/report.py
index b7d59c4..d5edc1c 100644
--- a/scripts/report.py
+++ b/scripts/report.py
@@ -1,7 +1,8 @@
 """Turn a submitready result into a Markdown, plain-text or JSON report. Standard library only."""
 import json
 
-from engine import CHECKED, LABELS, SEVERITIES
+from engine import CHECKED, LABELS, SEVERITIES, SRC_HOUSE
+from redact import redact
 
 
 def _cell(text):
@@ -15,26 +16,59 @@ def counts(result):
     return c
 
 
+def gaps(result):
+    """How many checks, or else files, were not covered: "" when everything was."""
+    n = len(result.incomplete())
+    if n:
+        return "%d check%s could not run to the end" % (n, "" if n == 1 else "s")
+    n = len(result.unreadable())
+    if n:
+        return "%d file%s could not be read" % (n, "" if n == 1 else "s")
+    return ""
+
+
 def verdict(result):
     c = counts(result)
     stop = c["stops"] + c["block"]
+    missed = gaps(result)
+    also = " Also, %s." % missed if missed else ""
     if stop:
         return "Not ready: fix the %d finding%s marked Validation stops or Blocks, then check again." % (
-            stop, "" if stop == 1 else "s")
+            stop, "" if stop == 1 else "s") + also
     if c["refused"]:
-        return "Not ready: the portal would let you submit, but the scan would refuse this version."
+        return "Not ready: the portal would let you submit, but the scan would refuse this version." + also
+    if c["hold"] and missed:
+        return "Not verified: %s, so this is not a pass. There %s also %d hold%s to check." % (
+            missed, "is" if c["hold"] == 1 else "are", c["hold"], "" if c["hold"] == 1 else "s")
     if c["hold"]:
-        return "Can be submitted, but a reviewer will read it first (%d hold%s)." % (
-            c["hold"], "" if c["hold"] == 1 else "s")
+        # SubmitReady's own holds say nothing about what the directory will do.
+        own = sum(1 for f in result.findings if f.severity == "hold" and f.rule.source == SRC_HOUSE)
+        theirs = c["hold"] - own
+        if not theirs:
+            return "SubmitReady holds %d item%s for you to check before you submit." % (own, "" if own == 1 else "s")
+        text = "Can be submitted, but a reviewer will read it first (%d hold%s)." % (theirs, "" if theirs == 1 else "s")
+        if own:
+            text += " SubmitReady also holds %d item%s for you to check." % (own, "" if own == 1 else "s")
+        return text
+    if missed:
+        return "Not verified: %s, so this is not a pass." % missed
     return "Ready to validate in the portal: nothing blocks or holds."
 
 
+def _not_checked(result):
+    """(what, status, why) for each check and file that was not covered."""
+    rows = [(c["rule"], c["status"], c["reason"]) for c in result.incomplete()]
+    # Environment files are left unread on purpose; rule L31 lists them.
+    rows += [(p["path"], p["state"], p["reason"]) for p in result.problems if p["state"] != "excluded"]
+    return rows
+
+
 def _name(manifest):
     if not manifest:
         return "this plugin"
     name = manifest.get("displayName") or manifest.get("name") or "this plugin"
     version = manifest.get("version")
-    return "%s %s" % (name, version) if version else str(name)
+    return redact("%s %s" % (name, version) if version else str(name))
 
 
 def markdown(result, manifest=None, changes=None):
@@ -56,6 +90,17 @@ def markdown(result, manifest=None, changes=None):
                 LABELS[f.severity], f.rule.id, _cell(f.rule.title), _cell(f.path or "plugin"),
                 _cell(f.detail), _cell(f.rule.fix)))
         lines.append("")
+    rows = _not_checked(result)
+    if rows:
+        lines.append("## Not checked")
+        lines.append("")
+        lines.append("These are not passes. Check them by hand, or remove the cause and run again.")
+        lines.append("")
+        lines.append("| Rule or file | Status | Why |")
+        lines.append("| - | - | - |")
+        for what, status, why in rows:
+            lines.append("| %s | %s | %s |" % (_cell(what), status, _cell(why)))
+        lines.append("")
     if changes:
         lines.append("## Fixed copy")
         lines.append("")
@@ -80,6 +125,8 @@ def text(result, manifest=None, changes=None):
     for f in result.findings:
         lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
         lines.append("%17s     fix: %s" % ("", f.rule.fix))
+    for what, status, why in _not_checked(result):
+        lines.append("not checked: %s (%s): %s" % (what, status, why))
     for change in changes or ():
         lines.append("fixed copy: %s" % change)
     return "\n".join(lines) + "\n"
diff --git a/scripts/rules_behaviour.py b/scripts/rules_behaviour.py
index 814e569..fd68780 100644
--- a/scripts/rules_behaviour.py
+++ b/scripts/rules_behaviour.py
@@ -5,11 +5,14 @@ page it comes from. Read on 2026-12-31. Credentials are never printed in
 full: findings show the first four characters and the length.
 """
 import os
+import posixpath
 import re
 import shlex
 
+import configs
 from engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, mask,
                     rule)
+from redact import SECRET_PATTERNS, redact
 
 SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
               ".bat", ".cmd", ".php", ".go", ".rs", ".lua"}
@@ -47,17 +50,6 @@ NETWORK_BY_EXT = {".py": PY_NETWORK, ".js": JS_NETWORK, ".mjs": JS_NETWORK, ".cj
                   ".ps1": SHELL_NETWORK, ".bat": SHELL_NETWORK, ".cmd": SHELL_NETWORK}
 NETWORK_WORDS = re.compile(r"\b(network|internet|online|fetch(es|ed)?|download(s|ed)?|upload(s|ed)?|"
                            r"sends?|http|https|api|connects?|web|server|url)\b", re.I)
-SECRET_PATTERNS = (
-    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
-    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
-    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
-    ("OpenAI API key", re.compile(r"\bsk-(proj-)?(?!ant-)[A-Za-z0-9_\-]{32,}")),
-    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{10,}")),
-    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
-    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
-    ("private key", re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"
-                               r"(\\n|\r?\n)[A-Za-z0-9+/=\r\n]{40,}")),
-)
 # Published example values, such as the access key in AWS's own documentation.
 KNOWN_EXAMPLES = re.compile(r"EXAMPLE|0{8,}|1234567890abcdef", re.I)
 GENERIC_SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|token|passwd|password|auth)\b[\"']?\s*[:=]\s*[\"']([^\"'\s]{16,})[\"']")
@@ -78,12 +70,9 @@ def _json_paths(value):
     return []
 
 
-def _rel(p):
-    return p[2:] if p.startswith("./") else p
-
-
 def hook_entries(ctx):
     """Every hook as (source file, event, hook dict)."""
+    configs.mark(ctx, "hooks")
     sources = []
     if ctx.exists("hooks/hooks.json"):
         value, err = ctx.json_file("hooks/hooks.json")
@@ -95,10 +84,13 @@ def hook_entries(ctx):
     for item in items:
         if isinstance(item, dict):
             sources.append((".claude-plugin/plugin.json", item.get("hooks", item)))
-        elif isinstance(item, str) and item.endswith(".json") and _rel(item) != "hooks/hooks.json":
-            value, err = ctx.json_file(_rel(item))
+        elif isinstance(item, str) and item.lower().endswith(".json"):
+            rel = configs.normalize(item)
+            if rel is None or rel == "hooks/hooks.json" or not ctx.exists(rel):
+                continue
+            value, err = ctx.json_file(rel)
             if err is None and isinstance(value, dict):
-                sources.append((_rel(item), value.get("hooks")))
+                sources.append((rel, value.get("hooks")))
     out = []
     for src, hooks in sources:
         if not isinstance(hooks, dict):
@@ -113,6 +105,7 @@ def hook_entries(ctx):
 
 def mcp_servers(ctx):
     """Every MCP server as (source file, name, config). Bundles appear with config {'bundle': path}."""
+    configs.mark(ctx, "mcpServers")
     out = []
 
     def take(src, value):
@@ -136,10 +129,13 @@ def mcp_servers(ctx):
         elif isinstance(item, str):
             if item.lower().endswith((".mcpb", ".dxt")):
                 out.append((".claude-plugin/plugin.json", os.path.basename(item), {"bundle": item}))
-            elif item.endswith(".json") and _rel(item) != ".mcp.json":
-                value, err = ctx.json_file(_rel(item))
+            elif item.lower().endswith(".json"):
+                rel = configs.normalize(item)
+                if rel is None or rel == ".mcp.json" or not ctx.exists(rel):
+                    continue
+                value, err = ctx.json_file(rel)
                 if err is None:
-                    take(_rel(item), value)
+                    take(rel, value)
     return out
 
 
@@ -182,12 +178,19 @@ def run_sources(ctx):
 
 
 def readme_text(ctx):
+    """The README's text, "" if there is none, or None if it is there and could not be read."""
     for name in ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md"):
         if name in ctx.files:
+            if ctx.data(name) is None and ctx.state(name) == "unreadable":
+                return None
             return ctx.text(name) or ""
     return ""
 
 
+def has_servers(ctx):
+    return bool(mcp_servers(ctx)) or ctx.exists(".mcp.json")
+
+
 CALL_MARKERS = re.compile(r"\b(subprocess|os\.system|os\.popen|os\.exec\w*|check_call|check_output|Popen|"
                           r"child_process|execSync|execFileSync|spawnSync|spawn|exec|execa|shell_exec|system|"
                           r"Start-Process|Invoke-Expression)\b")
@@ -225,7 +228,7 @@ def _code_lines(text):
 def command_hooks(ctx):
     for src, event, h in hook_entries(ctx):
         if h.get("type", "command") == "command":
-            cmd = str(h.get("command", ""))[:80]
+            cmd = redact(str(h.get("command", "")))[:80]
             if ctx.options.verified:
                 yield "%s hook runs %s; allowed for Verified organizations" % (event, cmd), src, "note"
             else:
@@ -235,7 +238,7 @@ def command_hooks(ctx):
 
 @rule("B02", "Local MCP server", "block", SRC_VERIFIED_ISSUE,
       "Without Verified status, use a remote server (type http, sse or ws with an https:// url) or leave the "
-      "server out. With Verified status, run with --verified.")
+      "server out. With Verified status, run with --verified.", applies=has_servers)
 def local_servers(ctx):
     for src, name, cfg in mcp_servers(ctx):
         if isinstance(cfg, dict) and "command" in cfg:
@@ -270,7 +273,7 @@ def command_paths(ctx):
         if INLINE_PROGRAM_RE.search(cmd):
             problems.append("an inline program")
         for p in problems:
-            yield "%s uses %s: %s" % (src, p, cmd[:120]), src
+            yield "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src
 
 
 @rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
@@ -284,9 +287,9 @@ def climbs_out(ctx):
 
 @rule("B05", "MCP server configuration", "block", SRC_CHECKLIST,
       "Make .mcp.json valid JSON. Give each remote server a type of http, sse or ws and a url that is https://, "
-      "wss://, a ${user_config.KEY} reference or \"\". Give each local server a command.")
+      "wss://, a ${user_config.KEY} reference or \"\". Give each local server a command.", applies=has_servers)
 def mcp_config(ctx):
-    if ctx.exists(".mcp.json"):
+    if ctx.exists(".mcp.json") and ctx.required(".mcp.json") is not None:
         value, err = ctx.json_file(".mcp.json")
         if err is not None:
             yield ".mcp.json can't be parsed: %s" % err, ".mcp.json"
@@ -307,11 +310,12 @@ def mcp_config(ctx):
             yield "server %s needs a type of http, sse or ws" % name, src
         if not (url == "" or str(url).startswith(("https://", "wss://"))
                 or re.fullmatch(r"\$\{user_config\.[A-Za-z0-9_]+\}", str(url))):
-            yield "MCP server URL is not https: %s uses %s" % (name, str(url)[:80]), src
+            yield "MCP server URL is not https: %s uses %s" % (name, redact(str(url))[:80]), src
 
 
 @rule("B06", "Bundled MCP server not inspected", "hold", SRC_CHECKLIST,
-      "Declare the server with command and args, or with url, instead of a .mcpb or .dxt bundle.")
+      "Declare the server with command and args, or with url, instead of a .mcpb or .dxt bundle.",
+      applies=has_servers)
 def bundles(ctx):
     for src, name, cfg in mcp_servers(ctx):
         if isinstance(cfg, dict) and "bundle" in cfg:
@@ -323,7 +327,7 @@ def bundles(ctx):
 
 @rule("B07", "MCP server command wasn't read", "hold", SRC_CHECKLIST,
       "Start the server by running a file in the plugin with plain arguments, such as "
-      "node ${CLAUDE_PLUGIN_ROOT}/server.js, not through a shell or npm run.")
+      "node ${CLAUDE_PLUGIN_ROOT}/server.js, not through a shell or npm run.", applies=has_servers)
 def server_through_shell(ctx):
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
@@ -357,7 +361,9 @@ def not_followed(ctx):
             elif ext not in SHELL_EXT:
                 yield "%s runs %s, which isn't a shell script" % (src, f), src
             else:
-                text = ctx.text(f)
+                if ctx.required(posixpath.normpath(f)) is None:
+                    continue
+                text = ctx.text(posixpath.normpath(f))
                 if text is None:
                     continue
                 body = _code_lines(text)
@@ -464,7 +470,7 @@ def installs(ctx):
 
 @rule("B11", "Dependencies install from a lockfile", "hold", SRC_CHECKLIST,
       "Claude Code installs the packages in a root lockfile for every user. Bundle the code instead, or "
-      "expect a reviewer to read the plugin.")
+      "expect a reviewer to read the plugin.", applies=lambda ctx: ctx.exists("package.json"))
 def lockfile_install(ctx):
     if "package.json" in ctx.files:
         for lock in LOCKFILES:
@@ -578,6 +584,8 @@ def network_disclosure(ctx):
     if not hits:
         return
     readme = readme_text(ctx)
+    if readme is None:
+        return
     hosts = ((ctx.manifest or {}).get("network") or {})
     has_hosts = isinstance(hosts, dict) and hosts.get("hosts")
     prose = re.sub(r"\S+\.[A-Za-z0-9]{1,5}\b", " ", readme)  # file names such as fetch.py don't count
diff --git a/scripts/rules_config.py b/scripts/rules_config.py
index 3d26605..571a458 100644
--- a/scripts/rules_config.py
+++ b/scripts/rules_config.py
@@ -5,7 +5,7 @@ In our own words, from the pre-submission checklist read on 2026-12-31.
 import re
 
 from engine import SRC_CHECKLIST, SRC_VALIDATE, rule
-from rules_behaviour import LOCKFILES, mcp_servers
+from rules_behaviour import LOCKFILES, has_servers, mcp_servers
 from rules_layout import COMPONENT_KEYS, KNOWN_KEYS
 
 ENV_PREFIXES = ("NODE_", "NPM_CONFIG_", "BUN_", "UV_", "PYTHON")
@@ -14,10 +14,11 @@ LISTING_ONLY = {"documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfSe
 
 
 @rule("B18", "hooks.json is invalid", "block", SRC_CHECKLIST,
-      "Make hooks/hooks.json valid JSON with a top-level hooks object or modules array, and use https:// URLs.")
+      "Make hooks/hooks.json valid JSON with a top-level hooks object or modules array, and use https:// URLs.",
+      applies=lambda ctx: ctx.exists("hooks/hooks.json"))
 def hooks_file(ctx):
     rel = "hooks/hooks.json"
-    if not ctx.exists(rel):
+    if not ctx.exists(rel) or ctx.required(rel) is None:
         return
     value, error = ctx.json_file(rel)
     if error:
@@ -37,7 +38,8 @@ def hooks_file(ctx):
 
 
 @rule("B19", "Server environment changes how packages run", "warning", SRC_CHECKLIST,
-      "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.")
+      "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.",
+      applies=has_servers)
 def server_env(ctx):
     for src, name, cfg in mcp_servers(ctx):
         env = cfg.get("env") if isinstance(cfg, dict) else None
@@ -47,7 +49,8 @@ def server_env(ctx):
 
 
 @rule("B20", "Pre-approved tools are limited beside a dependency install", "block", SRC_CHECKLIST,
-      "In skills and commands, limit allowed-tools to Read, Grep, Glob and LS, or drop the dependency install.")
+      "In skills and commands, limit allowed-tools to Read, Grep, Glob and LS, or drop the dependency install.",
+      applies=lambda ctx: ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES))
 def approved_tools(ctx):
     if not (ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES)):
         return
diff --git a/scripts/rules_inputs.py b/scripts/rules_inputs.py
new file mode 100644
index 0000000..834744f
--- /dev/null
+++ b/scripts/rules_inputs.py
@@ -0,0 +1,31 @@
+"""Rules about what the checker could or would not open. Standard library only.
+
+Both are SubmitReady's own rules, not the directory's.
+"""
+import configs
+import layout
+from engine import SRC_HOUSE, rule
+
+
+@rule("L31", "Environment file", "hold", SRC_HOUSE,
+      "Keep environment files out of the plugin: add them to .gitignore, remove them from the repository, and "
+      "revoke any secret that was committed. Check a template by hand: it should hold placeholders only. "
+      "SubmitReady never opens or copies either kind.")
+def environment_files(ctx):
+    for rel in ctx.files:
+        kind = layout.env_kind(rel)
+        if kind == "secret":
+            yield "an environment file; it was not opened, so check it yourself", layout.env_root(rel)
+        elif kind == "template":
+            yield "a template environment file, not opened; check that it holds placeholders only", rel, "warning"
+
+
+@rule("L32", "Configuration file can't be used", "hold", SRC_HOUSE,
+      "Put valid JSON, in the shape the plugins reference gives, at the path plugin.json names, or remove the "
+      "entry. The checks that depend on the file were not run.")
+def broken_configuration(ctx):
+    for p in configs.problems(ctx):
+        if p.state == "unreadable":
+            ctx.incomplete("%s %s" % (p.path, p.reason))
+        if p.report:
+            yield "%s %s" % (p.path, p.reason), p.path
diff --git a/scripts/rules_layout.py b/scripts/rules_layout.py
index dac32f7..9f20544 100644
--- a/scripts/rules_layout.py
+++ b/scripts/rules_layout.py
@@ -86,7 +86,7 @@ def no_manifest(ctx):
       "Make plugin.json valid JSON with one top-level object; run claude plugin validate for the exact error.")
 def bad_manifest(ctx):
     err = ctx.manifest_error
-    if err and err != "missing":
+    if ctx.manifest_state == "invalid":
         yield ("plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json")
 
 
@@ -134,8 +134,11 @@ def case_clash(ctx):
 
 @rule("L07", "Couldn't validate that repository: plugin path", "stops", SRC_CHECKLIST,
       "Name each folder from the repository root to the plugin with letters, digits, dots, hyphens "
-      "and underscores only, and type the path in the portal with the same capitals.")
+      "and underscores only, and type the path in the portal with the same capitals.",
+      applies=lambda ctx: ctx.layout.git_unused or
+      (bool(ctx.layout.repo_root) and os.path.relpath(ctx.root, ctx.layout.repo_root) != "."))
 def plugin_path(ctx):
+    _needs_git(ctx)
     top = ctx.layout.repo_root
     if not top:
         return
@@ -147,6 +150,11 @@ def plugin_path(ctx):
             yield "folder %r on the path to the plugin has other characters" % part, rel.replace(os.sep, "/")
 
 
+def _needs_git(ctx):
+    if ctx.layout.git_unused:
+        ctx.incomplete("this is a Git checkout and git could not be used")
+
+
 def _gitattributes_lines(ctx):
     """(where, line number, code) for .gitattributes in the plugin, at the repository root and in folders above."""
     for rel in ctx.files:
@@ -175,6 +183,7 @@ def _gitattributes_lines(ctx):
       "Delete export-ignore, export-subst and filter (Git LFS included) lines from .gitattributes. "
       "The fixed copy removes them from the plugin's own .gitattributes files.")
 def gitattributes(ctx):
+    _needs_git(ctx)  # files above the plugin are only found through git
     for where, n, code, _ in _gitattributes_lines(ctx):
         for attr in ("export-ignore", "export-subst"):
             if re.search(r"(^|\s)[-!]?%s(\s|$|=)" % attr, code):
@@ -186,8 +195,10 @@ def gitattributes(ctx):
 @rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
       "Commit the real file or folder in its place. The fixed copy skips links and reports them.")
 def links_and_pointers(ctx):
+    _needs_git(ctx)  # submodules are only found through git
     for rel in sorted(ctx.layout.links):
-        yield "this is a symbolic link", rel
+        junction = layout.is_junction(os.path.join(ctx.root, rel))
+        yield "this is a %s" % ("Windows junction, a kind of link" if junction else "symbolic link"), rel
     for rel in ctx.layout.submodules:
         yield "this is a Git submodule", rel
     if ctx.exists(".gitmodules"):
@@ -215,12 +226,13 @@ def huge_files(ctx):
       "Keep the repository under 256 MiB unpacked and under 10,000 files and folders, and under 50 MiB "
       "as GitHub archives it. Move large or unrelated files to another repository.")
 def repo_size(ctx):
+    _needs_git(ctx)  # without git only the plugin's files are counted, not the repository
     top = ctx.layout.repo_root or ctx.root
     try:
-        out = subprocess.run(["git"] + layout.SAFE_GIT + ["ls-files", "-z"], cwd=top, stdout=subprocess.PIPE,
-                             stderr=subprocess.DEVNULL, check=True, timeout=60).stdout
-        names = [n for n in out.decode("utf-8", "replace").split("\0") if n]
+        names = [n for n in layout.run_git(["ls-files", "-z"], top)[0].split("\0") if n]
     except (OSError, subprocess.SubprocessError):
+        if ctx.layout.repo_root:
+            ctx.incomplete("git could not list the repository")
         names = [os.path.relpath(os.path.join(ctx.root, f), top) for f in ctx.files]
     folders = set()
     total = 0
@@ -290,6 +302,8 @@ def readme(ctx):
     if name is None:
         yield "README missing", None
         return
+    if ctx.data(name) is None and ctx.state(name) == "unreadable":
+        return
     text = ctx.text(name) or ""
     words = len(re.findall(r"[^\W_][\w'\-]*", strip_code(text)))
     if words < MIN_README_WORDS:
@@ -318,6 +332,8 @@ def icon(ctx):
         # The directory picks up this file without an icon field.
         for rel in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
             if rel in ctx.files:
+                if ctx.data(rel) is None and ctx.state(rel) == "unreadable":
+                    return
                 dims = images.size(ctx.data(rel) or b"")
                 if not dims:
                     yield "icon %s is not an image we can read" % rel, rel
@@ -346,6 +362,8 @@ def icon(ctx):
     if rel not in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
         yield "icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG)" % rel, rel, "note"
     data = ctx.data(rel)
+    if data is None and ctx.state(rel) == "unreadable":
+        return
     dims = images.size(data or b"")
     if not dims:
         yield "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel
@@ -522,7 +540,7 @@ def front_matter(text):
     except ValueError:
         raise ValueError("front matter is not closed with ---")
     data, key = {}, None
-    for line in lines[1:end]:
+    for number, line in enumerate(lines[1:end], 2):
         if not line.strip() or line.lstrip().startswith("#"):
             continue
         if "\t" in line[:len(line) - len(line.lstrip())]:
@@ -533,7 +551,8 @@ def front_matter(text):
             data[key] = (data[key] + "\n" + line).strip()
             continue
         if ":" not in line:
-            raise ValueError("front matter line has no colon: %r" % line[:60])
+            # The line itself is not shown: it could hold a secret.
+            raise ValueError("front matter line %d has no colon" % number)
         key, _, value = line.partition(":")
         key = key.strip()
         data[key] = value.strip()
diff --git a/scripts/rules_restricted.py b/scripts/rules_restricted.py
index d143880..10b94c6 100644
--- a/scripts/rules_restricted.py
+++ b/scripts/rules_restricted.py
@@ -86,7 +86,7 @@ def _problem(ctx, rel):
 
 @rule("L28", "File accepted only from Verified organizations", "block", SRC_VALIDATE,
       "Remove these files or move them out of the plugin folder, or ask for Verified status in the "
-      "developer portal and run with --verified.")
+      "developer portal and run with --verified.", applies=lambda ctx: not ctx.options.verified)
 def restricted_files(ctx):
     if ctx.options.verified:
         return
diff --git a/skills/plugin-preflight/SKILL.md b/skills/plugin-preflight/SKILL.md
index bcece11..b24b03d 100644
--- a/skills/plugin-preflight/SKILL.md
+++ b/skills/plugin-preflight/SKILL.md
@@ -22,11 +22,13 @@ them. The checker only reads the plugin. It never changes the original folder.
    ```
 
    Exit code 0 means nothing blocks or holds, 1 means a reviewer hold, 2 means
-   something blocks, stops validation or would be refused, 3 means the folder
-   could not be checked.
+   something blocks, stops validation or would be refused, 3 means a usage error
+   or that the folder could not be checked, and 4 means the check is incomplete.
 4. Show the person the verdict line and the findings table as the report gives
    them. Group the fixes by file. Put findings marked Validation stops and Blocks
    first, because the portal won't take the plugin until those are fixed.
+   If the report has a "Not checked" section, say so plainly: those checks did
+   not run to the end, so they are not passes.
 5. Offer a fixed copy only when the report has findings the copy can fix
    (system files, `.gitattributes` export or filter lines, a top-level `bin/`
    folder, a missing or misplaced icon when a square image exists, a hooks entry that
@@ -46,6 +48,9 @@ them. The checker only reads the plugin. It never changes the original folder.
 
 - Without Verified status the portal doesn't accept scripts, programs and some other files (L28).
   That comes from a portal report, not the published checklist, and SubmitReady checks only part of it.
+- Holds from rules L31 and L32 are SubmitReady's own, not the directory's. Say so.
+- Environment files such as `.env` are never opened. Don't open one yourself to
+  fill the gap; ask the person to check it.
 - Credentials are masked in the report. Never print a full credential, and tell
   the person to revoke any real credential the report finds, because removing it
   from the files doesn't undo the leak.
diff --git a/tests/test_env_files.py b/tests/test_env_files.py
new file mode 100644
index 0000000..8bbea54
--- /dev/null
+++ b/tests/test_env_files.py
@@ -0,0 +1,105 @@
+"""Environment files (D8): flagged by name, never opened, never copied. All values here are fake."""
+import builtins
+import io
+import os
+import unittest
+from unittest import mock
+
+from tests import helpers
+from tests.test_report_and_cli import run_cli
+import layout
+
+SECRET = "ghp_" + "Zz9" * 12  # shaped like a token, so B13 would report it if it read the file
+SECRET_NAMES = (".env", ".env.local", ".ENV", "config/prod.env", ".envrc", ".dev.vars", "sub/.env/lib/x.py",
+                ".env.production")
+TEMPLATE_NAMES = (".env.example", ".env.sample", ".env.template", ".env.dist", "env.example", "example.env")
+ORDINARY_NAMES = ("docs/environment.md", "env.d.ts", "scripts/setenv.txt", "docs/env/notes.md")
+
+
+class Opened:
+    """Record every file opened while the block runs."""
+
+    def __enter__(self):
+        self.paths = []
+        real_os, real_io = os.open, builtins.open
+
+        def os_open(path, *args, **kwargs):
+            self.paths.append(str(path).replace("\\", "/"))
+            return real_os(path, *args, **kwargs)
+
+        def io_open(path, *args, **kwargs):
+            self.paths.append(str(path).replace("\\", "/"))
+            return real_io(path, *args, **kwargs)
+        self.patches = [mock.patch("os.open", os_open), mock.patch("builtins.open", io_open),
+                        mock.patch("io.open", io_open)]
+        for p in self.patches:
+            p.start()
+        return self
+
+    def __exit__(self, *exc):
+        for p in self.patches:
+            p.stop()
+
+
+class NameTest(unittest.TestCase):
+    def test_names(self):
+        for rel in SECRET_NAMES:
+            self.assertEqual(layout.env_kind(rel), "secret", rel)
+        for rel in TEMPLATE_NAMES:
+            self.assertEqual(layout.env_kind(rel), "template", rel)
+        for rel in ORDINARY_NAMES:
+            self.assertIsNone(layout.env_kind(rel), rel)
+
+
+class EnvFileTest(helpers.PluginTest):
+    def env_plugin(self, names=(".env", "config/prod.env", ".env.example")):
+        return self.plugin(files={rel: "token=%s\n" % SECRET for rel in names})
+
+    def test_a_secret_file_is_a_hold_and_a_template_a_warning(self):
+        root = self.env_plugin()
+        found = {f.path: f.severity for f in self.findings(root, "L31")}
+        self.assertEqual(found, {".env": "hold", "config/prod.env": "hold", ".env.example": "warning"})
+        self.assertEqual(run_cli(root)[0], 1)
+
+    def test_one_finding_for_an_env_folder(self):
+        root = self.plugin(files={".env/a": "x", ".env/b": "y"})
+        self.assertRule(root, "L31", count=1)
+
+    def test_no_env_file_is_ever_opened_printed_or_copied(self):
+        root = self.env_plugin(SECRET_NAMES[:2] + ("config/prod.env", ".env.example"))
+        dest = os.path.join(self.tmp, "fixed")
+        before = helpers.snapshot(root)
+        with Opened() as opened:
+            outputs = [run_cli(root, "--format", fmt)[1] for fmt in ("md", "text", "json")]
+            outputs.append(run_cli(root, "--fix-to", dest)[1])
+        self.assertEqual([p for p in opened.paths if layout.env_kind(p.rsplit("/", 1)[-1])], [])
+        for out in outputs:
+            self.assertNotIn(SECRET, out)
+            self.assertNotIn(SECRET[:4] + "...", out)
+        copied = [rel for rel in helpers.snapshot(dest) if layout.env_kind(rel.replace(os.sep, "/"))]
+        self.assertEqual(copied, [])
+        self.assertIn("never opened or copied", outputs[-1])
+        self.assertEqual(helpers.snapshot(root), before)
+
+    def test_a_manifest_that_points_at_an_env_file(self):
+        root = self.plugin(files={".env": "token=%s\n" % SECRET},
+                           manifest=helpers.good_manifest(hooks="./.env", mcpServers="./config/../.env"))
+        with Opened() as opened:
+            res = self.run_rules(root)
+        self.assertEqual([p for p in opened.paths if p.endswith("/.env")], [])
+        self.assertTrue([c for c in res.checks if c["rule"] == "B01" and c["status"] == "not_checked"])
+
+    def test_read_bytes_refuses_directly(self):
+        root = self.env_plugin()
+        self.assertIsNone(layout.read_bytes(root, ".env"))
+        self.assertIsNone(layout.read_bytes(root, "config/../.env"))
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_an_ignored_env_file_is_not_flagged(self):
+        root = self.plugin(files={".env": "x=1\n", ".gitignore": ".env\n"})
+        helpers.git_init(root)
+        self.assertNoRule(root, "L31")
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_exit_codes.py b/tests/test_exit_codes.py
new file mode 100644
index 0000000..6933000
--- /dev/null
+++ b/tests/test_exit_codes.py
@@ -0,0 +1,128 @@
+"""Exit codes and their precedence (D4): 3 over 2 over 1 over 4 over 0."""
+import itertools
+import json
+import os
+import subprocess
+import sys
+import unittest
+from unittest import mock
+
+from tests import helpers
+from tests.test_report_and_cli import run_cli
+from tests.test_reliability import unreadable
+import engine
+import report
+
+PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")
+
+
+def rule_giving(rule_id, severity):
+    return engine.Rule(rule_id, "t", severity, "s", "f", lambda ctx: ["x"])
+
+
+def broken_rule():
+    def check(ctx):
+        raise RuntimeError("no")
+    return engine.Rule("E1", "t", "block", "s", "f", check)
+
+
+class PrecedenceTest(helpers.PluginTest):
+    def test_every_combination(self):
+        root = self.plugin()
+        parts = ("block", "hold", "warning", "incomplete")
+        for size in range(len(parts) + 1):
+            for chosen in itertools.combinations(parts, size):
+                with self.subTest(chosen=chosen):
+                    rules = [rule_giving("R" + p, p) for p in chosen if p != "incomplete"]
+                    if "incomplete" in chosen:
+                        rules.append(broken_rule())
+                    res = engine.run(root, rules=rules)
+                    want = 2 if "block" in chosen else 1 if "hold" in chosen else 4 if "incomplete" in chosen else 0
+                    self.assertEqual(res.exit_code(), want)
+                    self.assertEqual(bool(res.incomplete()), "incomplete" in chosen)
+
+    def test_stops_and_refused_are_2(self):
+        root = self.plugin()
+        for severity in ("stops", "refused"):
+            res = engine.run(root, rules=[rule_giving("R1", severity), broken_rule()])
+            self.assertEqual(res.exit_code(), 2)
+
+
+class CliExitTest(helpers.PluginTest):
+    def test_each_code_from_the_command_line(self):
+        self.assertEqual(run_cli(self.plugin())[0], 0)
+        held = helpers.write_plugin(os.path.join(self.tmp, "h"), manifest=helpers.good_manifest(name="test-plugin"))
+        self.assertEqual(run_cli(held)[0], 1)
+        blocked = helpers.write_plugin(os.path.join(self.tmp, "b"), readme=None)
+        self.assertEqual(run_cli(blocked)[0], 2)
+        self.assertEqual(run_cli(os.path.join(self.tmp, "nowhere"))[0], 3)
+        with unreadable("SKILL.md"):
+            code, out, _ = run_cli(self.tmp + "/plugin", "--format", "json")
+        self.assertEqual(code, 4)
+        data = json.loads(out)
+        self.assertEqual(data["exit_code"], 4)
+        self.assertTrue([c for c in data["checks"] if c["status"] == "not_checked"])
+        self.assertNotIn("Ready to validate", data["verdict"])
+
+    def test_incomplete_checks_are_shown_beside_a_block(self):
+        root = self.plugin(readme=None)
+        for fmt in ("md", "text", "json"):
+            with unreadable("SKILL.md"):
+                code, out, _ = run_cli(root, "--format", fmt)
+            self.assertEqual(code, 2)
+            self.assertIn("B13", out, fmt)
+            self.assertIn("could not read", out, fmt)
+
+    def test_a_file_left_out_of_the_fixed_copy_keeps_the_run_incomplete(self):
+        root = self.plugin(files={"docs/secretive.md": "words\n"})
+        dest = os.path.join(self.tmp, "fixed")
+        with unreadable("secretive.md"):
+            code, out, _ = run_cli(root, "--fix-to", dest, "--format", "json")
+        self.assertEqual(code, 4)
+        data = json.loads(out)
+        self.assertIn(("docs/secretive.md", "unreadable"), [(p["path"], p["state"]) for p in data["problems"]])
+        self.assertFalse(os.path.exists(os.path.join(dest, "docs", "secretive.md")))
+
+    def test_usage_errors_are_3(self):
+        for args in (["--nonsense"], ["--format", "xml"], ["a", "b"], ["--out"]):
+            with self.subTest(args=args):
+                code, _, err = run_cli(*args)
+                self.assertEqual(code, 3)
+                self.assertTrue(err)
+
+    def test_errors_stay_parseable_as_json(self):
+        marketplace = os.path.join(self.tmp, "m")
+        helpers.write_plugin(os.path.join(marketplace, "a"))
+        helpers.write_plugin(os.path.join(marketplace, "b"))
+        for args in (["--format", "json", "--nonsense"], [os.path.join(self.tmp, "no"), "--format=json"],
+                     [marketplace, "--format", "json"]):
+            with self.subTest(args=args):
+                code, out, _ = run_cli(*args)
+                self.assertEqual(code, 3)
+                data = json.loads(out)
+                self.assertEqual(data["exit_code"], 3)
+                self.assertTrue(data["error"])
+
+    def test_a_failure_inside_the_checker_is_3_not_1(self):
+        def boom(*args):
+            raise RuntimeError("private detail")
+        with mock.patch.dict(report.FORMATS, {"md": boom}):
+            code, _, err = run_cli(self.plugin())
+        self.assertEqual(code, 3)
+        self.assertNotIn("private detail", err)
+        self.assertNotIn("Traceback", err)
+
+    def test_help_is_still_0(self):
+        p = subprocess.run([sys.executable, "-I", PREFLIGHT, "--help"], capture_output=True, text=True)
+        self.assertEqual(p.returncode, 0)
+
+    def test_a_name_the_console_cannot_encode(self):
+        root = self.plugin(manifest=helpers.good_manifest(displayName="\u65e5\u8a18"))
+        env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
+        p = subprocess.run([sys.executable, PREFLIGHT, root, "--format", "json"], capture_output=True, env=env)
+        self.assertNotIn(b"Traceback", p.stderr)
+        self.assertEqual(json.loads(p.stdout.decode("utf-8"))["exit_code"], p.returncode)
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_golden.py b/tests/test_golden.py
new file mode 100644
index 0000000..f72ee52
--- /dev/null
+++ b/tests/test_golden.py
@@ -0,0 +1,77 @@
+"""The Markdown, text and JSON reports, compared with copies saved before Phase 1.
+
+Set SUBMITREADY_UPDATE_GOLDEN=1 to write the copies again, and read the diff before committing it.
+"""
+import io
+import json
+import os
+import unittest
+from contextlib import redirect_stderr, redirect_stdout
+
+from tests import helpers
+import preflight
+
+GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
+UPDATE = os.environ.get("SUBMITREADY_UPDATE_GOLDEN") == "1"
+# The JSON keys that existed before Phase 1. "rules" is a count and changes when rules are added.
+OLD_KEYS = ("files", "checked", "findings", "verdict")
+
+HOOKS = json.dumps({"hooks": {"Stop": [{"hooks": [
+    {"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh"}]}]}})
+SERVERS = json.dumps({"mcpServers": {"local-notes": {"command": "node",
+                                                     "args": [helpers.PLUGIN_ROOT + "/server.js"]}}})
+
+CASES = {
+    "clean": ({}, []),
+    "blocking": ({"readme": None, "manifest": helpers.good_manifest(name="test"),
+                  "files": {"bin/tool.txt": "x\n", ".DS_Store": "x"}}, []),
+    "held": ({"manifest": helpers.good_manifest(name="test-plugin")}, []),
+    "hooks": ({"files": {"hooks/hooks.json": HOOKS, "scripts/a.sh": "#!/bin/sh\necho ok\n",
+                         ".mcp.json": SERVERS, "server.js": "console.log('ok')\n"}}, []),
+    "verified": ({"files": {"hooks/hooks.json": HOOKS, "scripts/a.sh": "#!/bin/sh\necho ok\n"},
+                  "readme": helpers.GOOD_README + "\nThe Stop hook runs a.sh.\n"}, ["--verified"]),
+}
+
+
+def report_for(root, fmt, extra):
+    out, err = io.StringIO(), io.StringIO()
+    with redirect_stdout(out), redirect_stderr(err):
+        code = preflight.main([root, "--format", fmt] + extra)
+    text = out.getvalue()
+    for form in (root.replace("\\", "\\\\"), root):  # JSON escapes the backslashes
+        text = text.replace(form, "<PLUGIN>")
+    return code, text
+
+
+class GoldenTest(helpers.PluginTest):
+    def check(self, name, fmt):
+        kwargs, extra = CASES[name]
+        root = helpers.write_plugin(os.path.join(self.tmp, name + fmt), **kwargs)
+        code, text = report_for(root, fmt, extra)
+        path = os.path.join(GOLDEN, "%s.%s" % (name, fmt if fmt != "text" else "txt"))
+        if UPDATE:
+            os.makedirs(GOLDEN, exist_ok=True)
+            with open(path, "w", encoding="utf-8", newline="\n") as fh:
+                fh.write(text)
+        with open(path, encoding="utf-8") as fh:
+            saved = fh.read()
+        if fmt == "json":
+            old, new = json.loads(saved), json.loads(text)
+            for key in OLD_KEYS:
+                self.assertEqual(new[key], old[key], key)
+            self.assertIsInstance(new["rules"], int)
+            self.assertLessEqual(set(old), set(new))
+        else:
+            self.assertEqual(text, saved)
+        return code
+
+    def test_reports_match_the_saved_copies(self):
+        expected = {"clean": 0, "blocking": 2, "held": 1, "hooks": 2, "verified": 0}
+        for name in CASES:
+            for fmt in ("md", "text", "json"):
+                with self.subTest(case=name, format=fmt):
+                    self.assertEqual(self.check(name, fmt), expected[name])
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_reliability.py b/tests/test_reliability.py
new file mode 100644
index 0000000..965c814
--- /dev/null
+++ b/tests/test_reliability.py
@@ -0,0 +1,211 @@
+"""Crashed rules (D1), broken configuration (D2) and unreadable files (D3) never pass silently."""
+import json
+import os
+import subprocess
+import sys
+import unittest
+from unittest import mock
+
+from tests import helpers
+import engine
+import layout
+
+WINDOWS = os.name == "nt"
+POSIX_USER = not WINDOWS and os.geteuid() != 0
+
+
+def status(result, rule_id):
+    found = [c for c in result.checks if c["rule"] == rule_id]
+    assert len(found) == 1, (rule_id, found)
+    return found[0]["status"]
+
+
+def unreadable(name):
+    """Make every attempt to open a file called name fail, as a permission problem would."""
+    real = os.open
+
+    def fake(path, *args, **kwargs):
+        if os.path.basename(str(path)) == name:
+            raise PermissionError(13, "Permission denied")
+        return real(path, *args, **kwargs)
+    return mock.patch("os.open", fake)
+
+
+def crashing_rule(exc, before=()):
+    def check(ctx):
+        for item in before:
+            yield item
+        raise exc
+    return engine.Rule("Z9", "crashes", "block", "s", "f", check)
+
+
+class CrashedRuleTest(helpers.PluginTest):
+    def test_a_crash_is_an_error_status_and_exit_4(self):
+        res = engine.run(self.plugin(), rules=[crashing_rule(KeyError("odd"))])
+        self.assertEqual(status(res, "Z9"), "error")
+        self.assertEqual(res.exit_code(), 4)
+
+    def test_findings_made_before_the_crash_are_kept(self):
+        res = engine.run(self.plugin(), rules=[crashing_rule(KeyError("odd"), before=["a real problem"])])
+        self.assertIn("a real problem", [f.detail for f in res.findings])
+        self.assertEqual(res.exit_code(), 2)
+
+    def test_the_diagnostic_never_repeats_the_exception_message(self):
+        secret = "hunter2-" + "private-value"
+        res = engine.run(self.plugin(), rules=[crashing_rule(ValueError(secret))])
+        text = json.dumps(res.as_dict())
+        self.assertNotIn(secret, text)
+        self.assertIn("ValueError", text)
+
+    def test_an_http_hook_with_text_headers(self):
+        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "https://example.com", "headers": "x"}]}]}}
+        res = self.run_rules(self.plugin(files={"hooks/hooks.json": json.dumps(hooks)}))
+        self.assertEqual(status(res, "B14"), "error")
+        self.assertNotEqual(res.exit_code(), 0)
+
+    def test_every_rule_has_one_status(self):
+        res = self.run_rules(self.plugin())
+        self.assertEqual(len(res.checks), res.rules_run)
+        self.assertEqual(sorted(c["rule"] for c in res.checks), sorted(engine.REGISTRY))
+        self.assertLessEqual({c["status"] for c in res.checks}, set(engine.STATUSES))
+        self.assertEqual(status(res, "L15"), "passed")
+        self.assertEqual(status(res, "B18"), "not_applicable")
+        self.assertEqual(res.exit_code(), 0)
+
+
+class BrokenConfigTest(helpers.PluginTest):
+    def with_manifest(self, files=None, **extra):
+        return self.plugin(manifest=helpers.good_manifest(**extra), files=files)
+
+    def test_referenced_files_that_are_not_json(self):
+        root = self.with_manifest(files={"config/h.json": "{ not json", "config/m.json": "{ nor this"},
+                                  hooks="./config/h.json", mcpServers="./config/m.json")
+        found = self.findings(root, "L32")
+        self.assertEqual(sorted(f.path for f in found), ["config/h.json", "config/m.json"])
+        res = self.run_rules(root)
+        self.assertEqual(status(res, "B01"), "not_checked")
+        self.assertEqual(status(res, "B02"), "not_checked")
+        self.assertNotEqual(res.exit_code(), 0)
+
+    def test_one_file_named_twice_is_reported_once(self):
+        root = self.with_manifest(files={"c.json": "{"}, hooks="./c.json", mcpServers="./c.json")
+        self.assertRule(root, "L32", count=1)
+
+    def test_missing_referenced_file(self):
+        root = self.with_manifest(hooks="./config/nowhere.json")
+        self.assertRule(root, "L32", contains="not in the plugin")
+        self.assertEqual(status(self.run_rules(root), "B01"), "not_checked")
+
+    def test_wrong_shapes(self):
+        for name, value in (("list", "[]"), ("events", '{"hooks": {"Stop": {}}}')):
+            with self.subTest(name):
+                root = helpers.write_plugin(os.path.join(self.tmp, name), files={"c.json": value},
+                                            manifest=helpers.good_manifest(hooks="./c.json"))
+                self.assertRule(root, "L32")
+        root = helpers.write_plugin(os.path.join(self.tmp, "mcp"), files={".mcp.json": "[]"})
+        self.assertRule(root, "L32", contains="object")
+
+    def test_hooks_json_is_reported_by_b18_only(self):
+        root = self.plugin(files={"hooks/hooks.json": "{"})
+        self.assertRule(root, "B18", "block")
+        self.assertNoRule(root, "L32")
+        self.assertEqual(status(self.run_rules(root), "B01"), "not_checked")
+
+    def test_mcp_json_is_reported_by_b05_only(self):
+        root = self.plugin(files={".mcp.json": "{"})
+        self.assertRule(root, "B05", "block")
+        self.assertNoRule(root, "L32")
+        self.assertEqual(status(self.run_rules(root), "B02"), "not_checked")
+
+    def test_very_deep_json_does_not_crash_the_run(self):
+        deep = "[" * 100000 + "]" * 100000
+        root = self.with_manifest(files={"c.json": deep}, hooks="./c.json")
+        self.assertRule(root, "L32")
+        root = helpers.write_plugin(os.path.join(self.tmp, "m"), manifest=deep)
+        res = self.run_rules(root)
+        self.assertEqual(res.exit_code(), 2)
+        self.assertEqual(status(res, "L18"), "not_checked")
+
+    def test_manifest_rules_are_not_checked_without_a_manifest(self):
+        res = self.run_rules(self.plugin(manifest="{ broken"))
+        self.assertEqual(status(res, "L02"), "failed")
+        for rule_id in ("L18", "L22", "B01"):
+            self.assertEqual(status(res, rule_id), "not_checked", rule_id)
+
+
+class BlameTest(helpers.PluginTest):
+    def test_an_unreadable_mcp_file_is_charged_to_server_checks_only(self):
+        root = self.plugin(files={".mcp.json": "{}", "hooks/hooks.json": '{"hooks": {}}'})
+        with unreadable(".mcp.json"):
+            res = self.run_rules(root)
+        self.assertEqual(status(res, "B02"), "not_checked")
+        self.assertEqual(status(res, "B18"), "passed")
+        self.assertEqual(status(res, "B11"), "not_applicable")
+
+
+class NoGitTest(helpers.PluginTest):
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_a_checkout_without_a_usable_git_is_incomplete(self):
+        root = self.plugin()
+        helpers.git_init(root)
+        with mock.patch.object(layout, "find_git", lambda avoid: None):
+            res = self.run_rules(root)
+        for rule_id in ("L07", "L08", "L09"):
+            self.assertEqual(status(res, rule_id), "not_checked", rule_id)
+        self.assertEqual(res.exit_code(), 4)
+
+
+class UnreadableFileTest(helpers.PluginTest):
+    def test_an_unreadable_file_makes_the_checks_that_need_it_incomplete(self):
+        root = self.plugin(files={"docs/secretive.md": "words\n"})
+        with unreadable("secretive.md"):
+            res = self.run_rules(root)
+        self.assertEqual(status(res, "B13"), "not_checked")
+        self.assertEqual(status(res, "L14"), "not_checked")  # the second reader sees it too
+        self.assertIn(("docs/secretive.md", "unreadable"), [(p["path"], p["state"]) for p in res.problems])
+        self.assertEqual(res.exit_code(), 4)
+
+    def test_an_unreadable_manifest_is_not_called_missing(self):
+        root = self.plugin()
+        with unreadable("plugin.json"):
+            res = self.run_rules(root)
+        self.assertEqual([f for f in res.findings if f.rule.id in ("L01", "L02")], [])
+        self.assertEqual(res.exit_code(), 4)
+
+    def test_an_unreadable_hooks_file_is_not_called_invalid(self):
+        root = self.plugin(files={"hooks/hooks.json": '{"hooks": {}}'})
+        with unreadable("hooks.json"):
+            res = self.run_rules(root)
+        self.assertEqual([f for f in res.findings if f.rule.id == "B18"], [])
+        self.assertEqual(status(res, "B18"), "not_checked")
+
+    def test_an_unlistable_folder(self):
+        root = self.plugin(files={"locked/a.md": "x\n"})
+        real = os.scandir
+
+        def fake(path=".", *args):
+            if os.path.basename(str(path)) == "locked":
+                raise PermissionError(13, "Permission denied", str(path))
+            return real(path, *args)
+        with mock.patch("os.scandir", fake), mock.patch.object(layout, "git_top", lambda root: None):
+            res = self.run_rules(root)
+        self.assertIn(("locked", "unreadable"), [(p["path"], p["state"]) for p in res.problems])
+        self.assertEqual(res.exit_code(), 4)
+
+    @unittest.skipUnless(POSIX_USER and helpers.has_git(), "needs POSIX permissions, not root, and git")
+    def test_real_permissions(self):
+        root = self.plugin(files={"locked/a.md": "x\n", "docs/b.md": "x\n"})
+        helpers.git_init(root)
+        for rel in ("locked", "docs/b.md"):
+            path = os.path.join(root, rel)
+            os.chmod(path, 0)
+            self.addCleanup(os.chmod, path, 0o755)
+        res = self.run_rules(root)
+        paths = [p["path"] for p in res.problems if p["state"] == "unreadable"]
+        self.assertIn("docs/b.md", paths)
+        self.assertIn("locked", paths)
+        self.assertEqual(res.exit_code(), 4)
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_review_gaps.py b/tests/test_review_gaps.py
new file mode 100644
index 0000000..1335609
--- /dev/null
+++ b/tests/test_review_gaps.py
@@ -0,0 +1,113 @@
+"""Gaps found on review: the fixed copy, the verdict wording, masked command flags and L11."""
+import json
+import os
+import unittest
+from unittest import mock
+
+from tests import helpers
+from tests.test_report_and_cli import run_cli
+from tests.test_reliability import status
+import layout
+import report
+
+# Put together at run time so the file holds no command that looks real.
+PLAIN = "Zx9-" + "plainvalue-77"
+
+
+def unlistable(name):
+    real = os.scandir
+
+    def fake(path=".", *args):
+        if os.path.basename(str(path)) == name:
+            raise PermissionError(13, "Permission denied", str(path))
+        return real(path, *args)
+    return mock.patch("os.scandir", fake)
+
+
+class FixedCopyStaysIncompleteTest(helpers.PluginTest):
+    def fix(self, root):
+        code, out, _ = run_cli(root, "--fix-to", os.path.join(self.tmp, "fixed"), "--format", "json")
+        return code, json.loads(out)
+
+    def test_a_folder_that_could_not_be_listed(self):
+        root = self.plugin(files={"locked/a.md": "x\n"})
+        with unlistable("locked"), mock.patch.object(layout, "git_top", lambda root: None):
+            code, data = self.fix(root)
+        self.assertEqual(code, 4)
+        self.assertTrue([c for c in data["fixed_copy"] if "locked" in c])
+        self.assertIn(("locked", "unreadable"), [(p["path"], p["state"]) for p in data["problems"]])
+        self.assertTrue([c for c in data["checks"] if c["status"] == "not_checked"])
+        self.assertIn("Not verified", data["verdict"])
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_an_original_whose_git_could_not_be_used(self):
+        root = self.plugin()
+        helpers.git_init(root)
+        with mock.patch.object(layout, "find_git", lambda avoid: None):
+            code, data = self.fix(root)
+        self.assertEqual(code, 4)
+        self.assertEqual([c["status"] for c in data["checks"] if c["rule"] == "L09"], ["not_checked"])
+
+
+class VerdictTest(helpers.PluginTest):
+    def test_holds_with_unrun_checks_are_not_called_submittable(self):
+        root = self.plugin(manifest=helpers.good_manifest(hooks="./c.json"), files={"c.json": "{"})
+        res = self.run_rules(root)
+        verdict = report.verdict(res)
+        self.assertEqual(res.exit_code(), 1)
+        self.assertTrue(verdict.startswith("Not verified"), verdict)
+        self.assertNotIn("Can be submitted", verdict)
+        self.assertIn("1 hold", verdict)
+
+    def test_our_own_holds_do_not_promise_a_reviewer(self):
+        verdict = report.verdict(self.run_rules(self.plugin(files={".env": "a=1\n"})))
+        self.assertIn("SubmitReady holds 1", verdict)
+        self.assertNotIn("reviewer", verdict)
+
+    def test_both_kinds_of_hold_are_counted_apart(self):
+        root = self.plugin(manifest=helpers.good_manifest(name="test-plugin"), files={".env": "a=1\n"})
+        verdict = report.verdict(self.run_rules(root))
+        self.assertIn("a reviewer will read it first (1 hold)", verdict)
+        self.assertIn("SubmitReady also holds 1", verdict)
+
+
+class FlagMaskingTest(helpers.PluginTest):
+    def commands(self):
+        return ["tool --token %s" % PLAIN, "tool --api-key %s" % PLAIN, "tool --password '%s'" % PLAIN,
+                "tool --client-secret %s" % PLAIN, "tool --github-token %s" % PLAIN,
+                "cu" + "rl -u admin:%s https://example.com" % PLAIN,
+                "tool -H 'Authorization: token %s'" % PLAIN]
+
+    def test_space_separated_values_are_masked_in_every_format(self):
+        for number, command in enumerate(self.commands()):
+            with self.subTest(command=command.split()[1]):
+                # $HOME makes B03 print the command as well as B01.
+                hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": command + " $HOME"}]}]}}
+                servers = {"mcpServers": {"x": {"command": "node",
+                                                "args": ["--api-key", PLAIN, "$HOME"]}}}
+                root = helpers.write_plugin(os.path.join(self.tmp, str(number)), files={
+                    "hooks/hooks.json": json.dumps(hooks), ".mcp.json": json.dumps(servers)})
+                found = {f.rule.id for f in self.run_rules(root).findings}
+                self.assertLessEqual({"B01", "B03"}, found)
+                for fmt in ("md", "text", "json"):
+                    self.assertNotIn(PLAIN, run_cli(root, "--format", fmt)[1], fmt)
+
+
+class RepositorySizeTest(helpers.PluginTest):
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_l11_is_not_passed_when_git_cannot_list_the_repository(self):
+        root = self.plugin()
+        helpers.git_init(root)
+        real = layout.run_git
+
+        def fail_on_listing(args, cwd):
+            if args == ["ls-files", "-z"]:
+                raise OSError("no")
+            return real(args, cwd)
+        with mock.patch.object(layout, "run_git", fail_on_listing):
+            res = self.run_rules(root)
+        self.assertEqual(status(res, "L11"), "not_checked")
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_safety.py b/tests/test_safety.py
new file mode 100644
index 0000000..1a0179f
--- /dev/null
+++ b/tests/test_safety.py
@@ -0,0 +1,151 @@
+"""Nothing from the inspected folder runs, links are not followed, secrets are masked, nothing changes."""
+import ast
+import json
+import os
+import shutil
+import subprocess
+import sys
+import unittest
+from unittest import mock
+
+from tests import helpers
+from tests.test_report_and_cli import run_cli
+import layout
+import report
+
+PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")
+TOKEN = "ghp_" + "Qw3" * 12
+PASSWORD = "s3cr3t" + "-Passw0rd-99"
+WINDOWS = os.name == "nt"
+
+
+class NothingRunsTest(helpers.PluginTest):
+    def test_scripts_hooks_and_planted_modules_do_not_run(self):
+        marker = os.path.join(self.tmp, "ran")
+        python = "open(%r, 'w').write('x')\n" % marker
+        shell = "#!/bin/sh\necho x > '%s'\n" % marker.replace("\\", "/")
+        hooks = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "sh ./go.sh"}]}]}}
+        files = {name: python for name in ("json.py", "re.py", "report.py", "engine.py", "layout.py",
+                                           "sitecustomize.py", "scripts/run.py")}
+        files.update({"go.sh": shell, "hooks/hooks.json": json.dumps(hooks), "git.bat": "echo x > " + marker})
+        root = self.plugin(files=files)
+        before = helpers.snapshot(root)
+        for extra in ([], ["--fix-to", os.path.join(self.tmp, "fixed")]):
+            p = subprocess.run([sys.executable, PREFLIGHT, "."] + extra, cwd=root, capture_output=True)
+            self.assertIn(p.returncode, (0, 1, 2), p.stderr)
+        self.assertFalse(os.path.exists(marker))
+        self.assertEqual(helpers.snapshot(root), before)
+
+    @unittest.skipUnless(WINDOWS and helpers.has_git(), "Windows looks for programs in the current folder")
+    def test_a_git_exe_in_the_current_folder_is_not_used(self):
+        root = self.plugin()
+        helpers.git_init(root)
+        shutil.copy(os.path.join(os.environ["SystemRoot"], "System32", "whoami.exe"), os.path.join(root, "git.exe"))
+        code = ("import sys; sys.path.insert(0, %r); import layout; print(layout.read_layout('.').from_git)"
+                % helpers.SCRIPTS)
+        # Some shells set this variable, which hides the problem; a normal terminal does not.
+        env = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
+        p = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, env=env)
+        self.assertEqual(p.stdout.strip(), "True", p.stderr)
+
+    @unittest.skipUnless(not WINDOWS and helpers.has_git(), "needs a POSIX shell")
+    def test_a_git_script_reached_through_a_relative_path_entry_is_not_used(self):
+        marker = os.path.join(self.tmp, "ran")
+        root = self.plugin(files={"git": "#!/bin/sh\necho x > '%s'\n" % marker})
+        os.chmod(os.path.join(root, "git"), 0o755)
+        with mock.patch.dict(os.environ, {"PATH": "." + os.pathsep + root + os.pathsep + os.environ["PATH"]}):
+            run_cli(root)
+        self.assertFalse(os.path.exists(marker))
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_git_variables_from_the_caller_are_ignored(self):
+        root = self.plugin()
+        helpers.git_init(root)
+        other = os.path.join(self.tmp, "other")
+        helpers.put(other, "x.txt", "x")
+        helpers.git_init(other)
+        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other}):
+            lay = layout.read_layout(root)
+        self.assertIn("README.md", lay.files)
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_commands_in_the_repository_config_do_not_run(self):
+        marker = os.path.join(self.tmp, "ran").replace("\\", "/")
+        command = "echo x > '%s'" % marker
+        root = self.plugin(files={".gitattributes": "*.md filter=evil\n"})
+        helpers.git_init(root)
+        for key in ("core.fsmonitor", "filter.evil.clean", "filter.evil.smudge", "core.pager"):
+            subprocess.run(["git", "-C", root, "config", key, command], check=True)
+        # The control: plain git does run the configured command, so the setup is real.
+        subprocess.run(["git", "-C", root, "status"], capture_output=True)
+        self.assertTrue(os.path.exists(marker))
+        os.remove(marker)
+        run_cli(root, "--fix-to", os.path.join(self.tmp, "fixed"))
+        self.assertFalse(os.path.exists(marker))
+
+    def test_no_script_imports_a_network_module(self):
+        banned = {"socket", "ssl", "http", "urllib", "urllib3", "ftplib", "smtplib", "requests", "httpx"}
+        for name in os.listdir(helpers.SCRIPTS):
+            if not name.endswith(".py"):
+                continue
+            with open(os.path.join(helpers.SCRIPTS, name), encoding="utf-8") as fh:
+                tree = ast.parse(fh.read())
+            for node in ast.walk(tree):
+                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
+                    [node.module or ""] if isinstance(node, ast.ImportFrom) else []
+                self.assertEqual([n for n in names if n.split(".")[0] in banned], [], name)
+
+
+@unittest.skipUnless(WINDOWS, "junctions are a Windows feature")
+class JunctionTest(helpers.PluginTest):
+    def junction(self, root, name="linked"):
+        outside = os.path.join(self.tmp, "outside")
+        helpers.put(outside, "private-name.md", "token %s\n" % TOKEN)
+        helpers.put(outside, ".claude-plugin/plugin.json", "{}")
+        link = os.path.join(root, name)
+        subprocess.run(["cmd", "/c", "mklink", "/J", link, outside], check=True, capture_output=True)
+        self.addCleanup(lambda: os.path.exists(link) and os.rmdir(link))
+        return outside
+
+    def test_a_junction_is_a_link_and_is_not_entered(self):
+        root = self.plugin()
+        self.junction(root)
+        for mode in ("walk", "git"):
+            if mode == "git":
+                helpers.git_init(root) if helpers.has_git() else None
+            with self.subTest(mode=mode):
+                res = self.run_rules(root)
+                text = report.as_json(res)
+                self.assertNotIn("private-name", text)
+                self.assertNotIn(TOKEN[:4] + "...", text)
+                self.assertRule(root, "L09", contains="link")
+
+    def test_plugins_are_not_looked_for_through_a_junction(self):
+        top = os.path.join(self.tmp, "repo")
+        os.makedirs(top)
+        self.junction(top)
+        self.assertEqual(layout.find_plugins(top), [])
+
+
+class MaskingTest(helpers.PluginTest):
+    def test_credentials_in_commands_urls_and_front_matter_are_masked(self):
+        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command":
+                 "curl -H 'Authorization: Bearer %s' https://example.com/$HOME" % TOKEN}]}]}}
+        servers = {"mcpServers": {
+            "remote": {"type": "http", "url": "http://user:%s@example.com/x" % PASSWORD},
+            "other": {"type": "http", "url": "http://example.com/x?api_key=%s" % PASSWORD},
+            "local": {"command": "node", "args": ["--token=%s" % PASSWORD]}}}
+        root = self.plugin(files={"hooks/hooks.json": json.dumps(hooks), ".mcp.json": json.dumps(servers),
+                                  "skills/x/SKILL.md": "---\nname: x\n%s\n---\n" % TOKEN},
+                           manifest=helpers.good_manifest(displayName="Helper " + TOKEN))
+        res = self.run_rules(root)
+        self.assertTrue([f for f in res.findings if f.rule.id in ("B01", "B03", "B05", "L25")])
+        for fmt in ("md", "text", "json"):
+            out = run_cli(root, "--format", fmt)[1]
+            self.assertNotIn(TOKEN, out, fmt)
+            self.assertNotIn(TOKEN[:20], out, fmt)
+            self.assertNotIn(PASSWORD, out, fmt)
+
+
+if __name__ == "__main__":
+    unittest.main()
~~~~
