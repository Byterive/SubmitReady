---
title: Architecture proposal
summary: One engine with per-platform adapters and rule profiles, plus the CLI, exit codes, detection, fixes, reports and native validators.
keywords: [architecture, adapters, cli, exit codes, detection]
status: draft
updated: 2027-01-01
---

# Architecture proposal

A Byterive recommendation, approved with changes on 2027-01-01 (section 12).
Only Phase 1 is built: statuses, exit codes and safe reading.

## 1. Approach

Extend the current engine in place. Keep `scripts/preflight.py` as the entry
point and keep every rule id. No existing file has to move.

```text
scripts/
  preflight.py        CLI (extended)
  engine.py           registry, statuses, result, exit code
  layout.py           file inventory and safe reads (shared)
  detect.py           which platforms a folder fits, with evidence
  manifests.py        load and type-check one manifest; JSON and TOML
  frontmatter.py      SKILL.md front matter (moved code, same behaviour)
  sources.py          source registry: id, URL, date, type
  adapters/           one small module per platform
    base.py claude.py openai.py antigravity.py gemini_cli.py
  rules_*.py          existing Claude modules, plus
  rules_skills.py     Agent Skills checks shared by platforms
  rules_openai.py rules_antigravity.py rules_gemini.py
  report.py fixcopy.py safe_write.py images.py
```

## 2. Data flow

```mermaid
flowchart LR
  P[folder or build set] --> I[file inventory]
  I --> D[detect platforms]
  D --> A[adapter for target]
  A --> C[Context: files, manifest, components]
  R[rule registry filtered by target] --> E[engine]
  C --> E
  E --> X[findings and check statuses]
  N[native validator, opt-in] --> X
  X --> O[Markdown, text, JSON]
```

## 3. Components

| component | responsibility |
|-|-|
| Shared engine | run the chosen rules, isolate failures, give every rule a status |
| Platform adapter | manifest locations, components and their paths, path variables, result labels, verdict wording, manual gates, native validator command |
| Rule profile | the set of rules registered for a target |
| Detection | evidence per platform; never picks when two fit |
| Manifest parsers | JSON and TOML (`tomllib`), errors with line numbers, never raises into rules |
| File inspection | today's layout.py; unreadable files are recorded, not skipped |
| Rule registry and sources | metadata in [03-RULE-ENGINE.md](03-RULE-ENGINE.md) |
| Fix engine | per-adapter list of safe fixes on the existing safe writer |
| Reporting | one result model, three renderers |

## 4. Adapter interface

```python
class Adapter:
    id = "openai"
    manifest_paths = ("plugin.json", ".codex-plugin/plugin.json")
    path_variables = ("PLUGIN_ROOT", "PLUGIN_DATA")
    def detect(self, layout): ...      # evidence list, possibly empty
    def load(self, layout): ...        # manifest and components
    def labels(self): ...              # internal severity -> platform words
    def manual_gates(self): ...        # things no local check can decide
    def fixes(self): ...               # safe fixes, may be empty
    def native_command(self, root): ... # or None
```

A new platform is one adapter, one rules module and its sources. The engine
does not change.

## 5. Detection

| evidence | suggests |
|-|-|
| `.claude-plugin/plugin.json` | Claude; also a valid OpenAI skills-only upload |
| `.codex-plugin/plugin.json` | OpenAI |
| `gemini-extension.json` | Gemini CLI |
| `.antigravity-plugin/plugin.json` | Antigravity |
| root `plugin.json` with an agent-plugins.org `$schema` | Agent Plugins: OpenAI and Antigravity |
| root `plugin.json` with the antigravity.google `$schema` | Antigravity |
| root `plugin.json` without `$schema` | ambiguous: say so |

Only `skills/*/SKILL.md`, with no manifest, is "a skill folder, no platform".

## 6. Command line

Existing commands keep their meaning.

| command | behaviour |
|-|-|
| `preflight.py ./plugin` | Claude, as today (Q46) |
| `--target claude\|openai\|antigravity\|gemini-cli` | that profile |
| `./builds --all-targets` | find **every package** under the folder and check each against its detected platform |
| `./plugin --compatibility` | check **one source** against all four profiles and print ready, blocked, needs conversion or can't tell |
| `--format json` | as today, plus new keys |
| `--fix-to DIR` | safe fixes for the selected target |
| `--native` | also run the platform's own validator (Q47) |
| `--list-rules [--target T]` | list rules with sources |

`--target` can't be combined with `--all-targets` or `--compatibility`.
`--fix-to` needs exactly one target. A folder holding several plugins still
asks you to pick one, except under `--all-targets`.

## 7. Exit codes

| code | today | proposed |
|-|-|-|
| 0 | nothing blocks or holds | and every automatable check ran |
| 1 | hold | unchanged |
| 2 | blocks, stops or refused; also usage errors | blocks, stops or refused only |
| 3 | folder could not be checked | also usage errors |
| 4 | none | incomplete: a check errored or could not run, and nothing else gave 1 or 2 (Q45 A, built) |

One order for one package and for several; the first that applies wins: 3, 2,
1, 4, 0. Incomplete checks are always listed, whatever the code.
Manual gates never change the exit code; they are always printed.

This changes behaviour only where today's 0 is wrong (defects D1 and D2) and
for usage errors. Scripts that treat 2 as "bad arguments" are affected.

## 8. Backward compatibility

- Same command, flags, rule ids, severity names and default target.
- JSON keeps `plugin`, `files`, `rules`, `checked`, `findings`, `verdict`,
  `fixed_copy`; new keys are `schema_version`, `target`, `checks`,
  `not_checked`.
- Markdown keeps its table columns.
- A golden-output test, written before any refactor, guards all of this.

## 9. Safe fix engine

A fix must not change what the plugin does. Today's Claude fixes stay.
Candidate shared fixes: drop system files, links, export and filter lines.
Writing a manifest for another platform is a **conversion**, not a fix, and is
out of scope until asked for.

## 10. Native validator integration

| target | command |
|-|-|
| Claude | `claude plugin validate PATH --profile directory --json` |
| Antigravity | `agy plugin validate --json --strict PATH` |
| OpenAI, Gemini CLI | none found |

Off by default. It runs a third-party program on untrusted input, and whether
it stays offline or runs plugin content is UNKNOWN for `agy`. Fixed argument
list, no shell, timeout, output capped and masked. Run it from an empty folder
of our own, never from inside the inspected plugin. A missing tool reports
`not_checked` only when `--native` was asked for. README and PRIVACY must say
this before it ships.

## 11. Safety rules kept

Never execute, import or install anything from an inspected plugin. No network
from our scripts. `.env` files are to be flagged by
name and never opened or copied; today's code does not do this (audit D8), and
Phase 1 fixes it. Credentials
stay masked. Archives, if supported later, are read with `zipfile` without
extracting, with entry and size limits.

## 12. Amendment: a standalone product (approved 2027-01-01)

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
