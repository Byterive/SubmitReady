---
title: Existing implementation audit
summary: What the code does today, the baseline test results, Claude couplings, reusable parts, defects, gaps and portal findings.
keywords: [audit, baseline, tech debt, claude, tests]
status: confirmed
updated: 2027-01-01
---

# Existing implementation audit

Audited commit: d7aa7e1 (main). Nothing in `scripts/` or `tests/` was changed.

## 1. What exists

| part | lines | role |
|-|-|-|
| scripts/preflight.py | 107 | CLI, plugin discovery, rule loading |
| scripts/engine.py | 255 | registry, Context, Result, exit code |
| scripts/layout.py | 157 | file listing (git or walk), safe reads |
| scripts/rules_layout.py | 601 | L01 to L27 |
| scripts/rules_behaviour.py | 626 | B01 to B17 |
| scripts/rules_config.py | 86 | B18 to B20, L29, L30 |
| scripts/rules_restricted.py | 109 | L28 |
| scripts/images.py | 77 | image type, size, completeness |
| scripts/report.py | 96 | Markdown, text, JSON |
| scripts/fixcopy.py | 184 | safe fixed copy |
| scripts/safe_write.py | 126 | atomic, guarded writes |
| skills/plugin-preflight | 59 | the skill that runs the CLI |
| tests | 9 test files | unittest, dummy plugins built at run time |

50 rules, standard library only, no network imports.

## 2. Baseline (2027-01-01, Windows 11, Python 3.14.6, Git 2.53)

| command | result |
|-|-|
| `python -m unittest discover -s tests -t .` | exit 0; 148 run, 146 passed, 2 skipped |
| `python -I scripts/preflight.py . --verified` | exit 0; 4 warnings (L29 three times, L30), 1 note (L17) |
| `python -I scripts/preflight.py .` | exit 2; SubmitReady's own scripts block under L28 without Verified status |
| `claude plugin validate . --profile directory` (2.1.357) | exit 0; passed with a warning about a local CLAUDE.md; directory checks found nothing |

Skipped: `test_L06_names_differ_only_by_capitals` and
`test_L26_component_spelling` (need a case-sensitive file system).

Limits of this evidence: Windows only; Python 3.11 not run; GitHub CI has not
run successfully; no skill run in a live session.

**Superseded on 2027-01-01.** The sentence about CI was wrong when written: the
workflow had passed on Ubuntu with Python 3.11 and 3.13 for pull request #12 on
2026-12-31. Only the runs on earlier commits had failed. For the Phase 1
baseline, which adds Python 3.11 and Linux, see
[phase-01/TEST-RESULTS.md](phase-01/TEST-RESULTS.md).

## 3. Defects found in this audit

| id | defect | evidence | severity |
|-|-|-|-|
| D1 | A rule that raises becomes a **warning**, so a crashed blocking or hold rule ends "Ready", exit 0 | reproduced: a hook whose `headers` is a string crashes B14; exit 0 | high |
| D2 | Invalid JSON in a hooks or MCP file named by `plugin.json` gives **no finding** | reproduced with two broken referenced files: exit 0, "Ready", only the unrelated L17 icon warning | high |
| D3 | An unreadable file is skipped silently: `Context.data` returns None and L14, L28, B13 move on | code reading, not reproduced | medium |
| D4 | Exit 2 means both "blocks" and a command-line usage error | reproduced with an unknown argument | medium |
| D5 | One global check date; `rule()` never passes a per-rule date | code reading | medium |
| D6 | `rules_layout.py` and `rules_behaviour.py` exceed the 400-line budget | line count | low |
| D7 | The layout is read twice per run | preflight.py | low |
| D8 | A `.env` file that git does not ignore is read like any text file (B13, L14, L28) and copied by `--fix-to`, against the project's own rule | code reading, not reproduced | high |

## 4. Hardcoded Claude dependencies

| where | coupling |
|-|-|
| layout.py | `MANIFEST` path; `find_plugins` only knows Claude plugins |
| engine.py | `Context.manifest`; severity labels and order copy the Claude portal; one `CHECKED` date; global `REGISTRY`; `Options.verified` |
| preflight.py | `RULE_MODULES`; messages; no target concept |
| report.py | title and verdict text name the Claude portal |
| rules_layout.py | reserved names, component folders, icon rules, manifest keys |
| rules_behaviour.py | `CLAUDE_PLUGIN_ROOT`, `user_config`, `.mcp.json`, Claude hook shapes, `!` lines |
| rules_restricted.py | `.claude-plugin` and `.claude` folder rules |
| fixcopy.py | Claude icon location, variable rewrite, manifest edits |
| tests | Claude manifest built by `helpers.good_manifest` |
| skill, README, PRIVACY, plugin.json | describe Claude only |

## 5. Reusable as it is, or nearly

- layout.py file listing and link-safe reads (manifest name becomes a parameter)
- safe_write.py, images.py
- engine: registry, findings, sorting, exception isolation
- report.py formats
- platform-neutral checks: system files, Windows-safe names, case collisions,
  links, sizes, counts, binaries, README, licence, credentials, installs,
  launchers, unreadable code, network disclosure
- the test pattern of building fixtures at run time

## 6. Missing tests and coverage

- Every rule id appears in the tests; that does not show each has both a
  passing and a failing case. No coverage measurement exists.
- No test for D2, D3, D4; test_engine covers the crash message but not the
  exit code it leads to.
- No golden-output test, so report changes are not detected as regressions.
- No test of the skill.
- No Linux or macOS run.

## 7. Gaps against the current Claude checklist (CL-CHECK)

| gap | note |
|-|-|
| Lockfile rules for Verified publishers (sha512, 2 MiB, registry, overrides, workspaces, install scripts, conflict marks, exact `uv` options) | not checked |
| Hook event names and hook types | B18 checks shape and URLs only |
| LSP server commands | behaviour rules read MCP and hooks only |
| `bun` or `deno` file runs that can download imports | not in the install pattern |
| Text files that aren't UTF-8 or exceed 4 MiB in run paths | not checked |
| Brand, look-alike and taken names; forks | cannot be decided offline; say so in the report |
| Policy requirements (example prompts, support contact, privacy policy) | not checked |
| Marketplace-reserved names | only partly listed |

## 8. Portal findings reviewed (observed 2026-12-31, from local records)

| finding | SubmitReady then | now |
|-|-|-|
| Restricted files, blocking | missed | L28 |
| Image or font the code could run, refused | held | L24 refused without Verified |
| Unrecognized manifest fields; foreign `icon` field | missed | L29, L30 |
| Icon location note | wrong advice | L17 |
| May use a credential from the machine | missed | still missed, trigger unknown |
| Directory policy check flags words such as package and settings file names | missed | open pull request #12 adds warning B21 |

Finding counts for L24 differed between the portal and SubmitReady on one
plugin. The portal did not name the files, so the cause is UNKNOWN.

## 9. Found during Phase 1, and what happened to each defect

| id | defect | state |
|-|-|-|
| D1, D2, D3, D4, D8 | see section 3 | fixed in Phase 1 |
| D9 | in a normal Windows terminal, a `git.exe` in the current folder was run instead of Git | found and fixed in Phase 1 |
| D10 | a password in an MCP URL, or a token in a hook command, was printed in full | found and fixed in Phase 1 |
| D5, D6, D7 | see section 3 | open |

Details: [phase-01/SECURITY-REVIEW.md](phase-01/SECURITY-REVIEW.md).
