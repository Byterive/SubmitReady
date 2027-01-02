---
title: Implementation roadmap
summary: Twelve independently testable phases (revised 2027-01-01), each with dependencies, tasks, files, acceptance, tests and rollback.
keywords: [roadmap, phases, rollback, acceptance]
status: draft
updated: 2027-01-01
---

# Implementation roadmap

Revised when Phase 0 was approved: SubmitReady is a standalone product whose
main interface is the command line ([02-ARCHITECTURE.md](02-ARCHITECTURE.md)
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

## Phase 1: reliability, security and silent passes

- **State:** built, waiting for review ([phase-01/REVIEW.md](phase-01/REVIEW.md)).
- **Needs:** Q45, Q54.
- **Tasks:** check statuses; D1, D2, D3, D4, D8; the security requirements;
  golden reports.
- **Files:** scripts/, tests/, README, PRIVACY.md, CHANGELOG.md, skill.
- **Accept:** AC9, AC14 to AC17; old JSON keys unchanged.
- **Test:** unit, regression, security, golden.
- **Rollback:** revert; exit codes return to their old values.

## Phase 2: standalone CLI, Python API and automation contract

**Implemented 2027-01-02, waiting for review:** [phase-02](phase-02/IMPLEMENTATION-REPORT.md). The engine moved into submitready/ and preflight.py became a wrapper.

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

## Phase 3: rule metadata, evidence and sources

- **Needs:** Phase 2.
- **Tasks:** evidence type, confidence and per-rule date; sources.py; ruleset
  version; meta-test; richer `rules list`.
- **Files:** engine.py, sources.py (new), rule modules, report.py, tests.
- **Accept:** AC11, AC12; findings and exit codes unchanged.
- **Test:** golden, meta.
- **Rollback:** revert; no behaviour depends on it.

## Phase 4: Claude validation improvements

- **Needs:** Phase 3. The dummy-plugin Validate run for B01 and B02 (Q50, Q53).
- **Tasks:** lockfile rules, hook events and types, LSP commands, bun and deno
  runs, L09 split, manual checks for names and policy. Split the two oversized
  rule files only with approval to move code.
- **Files:** rule modules, README, tests.
- **Accept:** each gap in the audit is closed or listed as not checked.
- **Test:** unit; real-world spot check on kickoff and guidebook.
- **Rollback:** per rule module.

## Approved order and distribution strategy (2027-01-02)

- Phase 4B.1: Claude validation improvements that need no portal evidence (built; see phase-04b1/REVIEW.md).
- Phase 4B: B01 and B02 from the portal probe results (waiting); the B07 question is decided with them.
- Then the Claude release branch, written by CI from an explicit include list, before the next submission.
- Then the standard, strict and documented-only profiles.
- Antigravity: publish a package from GitHub first. Apply to the Antigravity Marketplace later, once the publisher details it would be listed under are settled.
- OpenAI: ask about eligibility before building a submission.

Nothing here is published, submitted or applied for.

## Phase 5: platform adapters

- **Needs:** Phases 3 and 4; Q46.
- **Tasks:** adapter base and Claude adapter; detect.py; manifests.py; move
  front matter parsing to a shared module; `--target claude`; rules_skills.py.
- **Files:** adapters/, detect.py, manifests.py, frontmatter.py, CLI, engine.py,
  layout.py, rule modules, tests.
- **Accept:** `--target claude` output equals no target; the detection table is
  tested, ambiguous cases included; AC8.
- **Test:** golden, unit.
- **Rollback:** revert; no other platform exists yet.

## Phase 6: OpenAI validation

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

## Phase 7: Antigravity validation

- **Needs:** Phase 5; re-read the AG pages.
- **Tasks:** both manifest locations, schema checks without fetching the
  schema, naming, marketplace fields, logo, ignored files, hooks and MCP.
- **Files:** adapters/antigravity.py, rules_antigravity.py, sources.py, tests.
- **Accept:** the documentation's examples pass; each documented pitfall fails.
- **Test:** unit; compare with `agy plugin validate` once installed.
- **Rollback:** remove the adapter and module.

## Phase 8: Gemini CLI validation (legacy)

- **Needs:** Phase 5; Q48.
- **Tasks:** manifest, name and folder, TOML commands and policies, skills,
  hooks path, settings, shutdown notice.
- **Files:** adapters/gemini_cli.py, rules_gemini.py, tests.
- **Accept:** labelled legacy on every report.
- **Test:** unit.
- **Rollback:** remove the adapter and module.

## Phase 9: cross-platform compatibility

- **Needs:** Phases 6 and 7; 8 if kept.
- **Tasks:** `--all-targets`, `--compatibility`, JSON keys, combined exit code,
  skill update.
- **Files:** CLI, report.py, engine.py, skill, README, tests.
- **Accept:** AC5 to AC7, AC13; ambiguous packages are never guessed.
- **Test:** integration, compatibility.
- **Rollback:** revert; single targets keep working.

## Phase 10: safe fixes and native validators

- **Needs:** Phase 9; Q47.
- **Tasks:** shared safe fixes for new targets; `--native` runner.
- **Files:** native.py (new), fixcopy.py, adapters, PRIVACY.md, README.
- **Accept:** nothing external runs without the flag; the inspected folder is
  unchanged.
- **Test:** fake executables, timeout, huge output, security.
- **Rollback:** remove the flag.

## Phase 11: ZIP inspection and CI/CD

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

## Phase 12: real-world testing, packaging and release

- **Needs:** all chosen phases.
- **Tasks:** the read-only repository runs, Linux, macOS and Python 3.11 runs,
  plugin packages per platform (Q43: command line first), docs, version.
- **Files:** docs, manifests, README, PRIVACY.md, CHANGELOG.md.
- **Accept:** [08-ACCEPTANCE-CRITERIA.md](08-ACCEPTANCE-CRITERIA.md) traced
  with evidence.
- **Test:** real-world, compatibility and security tests and the full suite on
  each system.
- **Rollback:** do not tag the release.

## Superseded: the ten-phase sequence of Phase 0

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
