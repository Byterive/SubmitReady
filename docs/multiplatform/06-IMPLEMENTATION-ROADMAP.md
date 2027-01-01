---
title: Implementation roadmap
summary: Ten independently testable phases, each with prerequisites, tasks, files, acceptance, tests and rollback.
keywords: [roadmap, phases, rollback, acceptance]
status: draft
updated: 2027-01-01
---

# Implementation roadmap

Each phase is its own branch and pull request into
`feature/multi-platform-validation`. Rollback is reverting that merge unless a
row says more. Nothing merges to main without approval.

```mermaid
flowchart LR
  P1[1 trust fixes] --> P2[2 metadata] --> P3[3 Claude gaps]
  P2 --> P4[4 adapters] --> P5[5 OpenAI]
  P4 --> P6[6 Antigravity]
  P4 --> P7[7 Gemini CLI]
  P5 --> P8[8 multi-target]
  P6 --> P8
  P8 --> P9[9 native and fixes] --> P10[10 validation and release]
```

## Phase 1: stop silent passes

- **Needs:** Q45, Q54; Q36 (pull request #12) merged or closed.
- **Tasks:** write golden tests; add check statuses; report D1 to D3 as
  incomplete; move usage errors to exit 3; flag `.env` files by name and never
  open or copy them (D8).
- **Files:** engine.py, preflight.py, report.py, layout.py, rule modules where
  parse errors are swallowed, fixcopy.py, tests, README, skill.
- **Accept:** the two audit reproductions end non-zero and say why; all earlier
  tests pass; golden output differs only in the new lines; no `.env` file is
  opened or copied.
- **Test:** unit and regression.
- **Rollback:** revert; exit codes return to today's.

## Phase 2: rule metadata and sources

- **Needs:** Phase 1.
- **Tasks:** add metadata fields with defaults; sources.py; per-rule dates;
  meta-test; richer `--list-rules`.
- **Files:** engine.py, sources.py (new), rule modules, report.py, tests.
- **Accept:** all 50 rules have source, evidence and confidence; findings and
  exit codes unchanged.
- **Test:** golden, meta.
- **Rollback:** revert; no behaviour depended on it.

## Phase 3: Claude gaps and conflicts

- **Needs:** Phase 2; Q49, Q50, Q53.
- **Tasks:** lockfile rules, hook events and types, LSP commands, bun and deno
  runs, L09 split, manual gates for names and policy. Split the two oversized
  rule files only with approval to move code.
- **Files:** rule modules, README, tests.
- **Accept:** each gap in the audit is closed or listed as not checked.
- **Test:** unit; real-world spot check on kickoff and guidebook.
- **Rollback:** per rule module.

## Phase 4: adapters and targets

- **Needs:** Phase 2; Q46.
- **Tasks:** adapter base and Claude adapter; detect.py; manifests.py; move
  front matter parsing to a shared module; `--target claude`; rules_skills.py.
- **Files:** adapters/, detect.py, manifests.py, frontmatter.py, preflight.py,
  engine.py, layout.py, rules_layout.py, tests.
- **Accept:** `--target claude` output equals no target; detection table in the
  architecture document is tested, including ambiguous cases.
- **Test:** golden, unit.
- **Rollback:** revert; no other platform exists yet.

## Phase 5: OpenAI profile

- **Needs:** Phase 4; re-read OA pages; Q44.
- **Tasks:** manifest, listing (upload and final limits), skills, archive-like
  limits on the folder, icons, hooks and apps, Claude-only parts, manual gates
  including the skills-only publisher limit and local execution.
- **Files:** adapters/openai.py, rules_openai.py, sources.py, tests, README.
- **Accept:** every error family in OA-ERRORS is either a rule or listed as not
  checked; the gate appears on every OpenAI report.
- **Test:** unit at each limit; one hand-made upload compared if the account
  allows, without submitting.
- **Rollback:** remove the adapter and module.

## Phase 6: Antigravity profile

- **Needs:** Phase 4; re-read AG pages.
- **Tasks:** both manifest locations, schema checks without fetching the
  schema, naming, marketplace fields, logo, ignored files, hooks and MCP.
- **Files:** adapters/antigravity.py, rules_antigravity.py, sources.py, tests.
- **Accept:** the documentation's examples pass; each documented pitfall fails.
- **Test:** unit; compare with `agy plugin validate` once installed.
- **Rollback:** remove the adapter and module.

## Phase 7: Gemini CLI profile (legacy)

- **Needs:** Phase 4; Q48.
- **Tasks:** manifest, name and folder, TOML commands and policies, skills,
  hooks path, settings, shutdown notice.
- **Files:** adapters/gemini_cli.py, rules_gemini.py, tests.
- **Accept:** labelled legacy on every report.
- **Test:** unit.
- **Rollback:** remove the adapter and module.

## Phase 8: all targets and compatibility

- **Needs:** Phases 5 and 6; 7 if kept.
- **Tasks:** `--all-targets`, `--compatibility`, JSON keys, combined exit code,
  skill update.
- **Files:** preflight.py, report.py, engine.py, skill, README, tests.
- **Accept:** a folder of mixed builds gives one report per package; ambiguous
  packages are never guessed.
- **Test:** integration, compatibility.
- **Rollback:** revert; single targets keep working.

## Phase 9: native validators and per-target fixes

- **Needs:** Phase 8; Q47.
- **Tasks:** `--native` runner; shared safe fixes for new targets.
- **Files:** native.py (new), fixcopy.py, adapters, PRIVACY.md, README.
- **Accept:** nothing external runs without the flag; snapshot of the inspected
  folder unchanged.
- **Test:** fake executables, timeout, huge output, security.
- **Rollback:** remove the flag.

## Phase 10: real-world validation and release

- **Needs:** all chosen phases.
- **Tasks:** the read-only repository runs, Linux and Python 3.11 runs, docs,
  plugin.json description, CHANGELOG, version.
- **Files:** docs, plugin.json, README, PRIVACY.md, CHANGELOG.md.
- **Accept:** [08-ACCEPTANCE-CRITERIA.md](08-ACCEPTANCE-CRITERIA.md) traced
  with evidence.
- **Test:** real-world, compatibility and security tests, and the full suite on
  Linux and Python 3.11.
- **Rollback:** do not tag the release.

## Rough effort

Phases 1, 2 and 4 are the smallest risk and unlock the rest. Phase 5 is the
largest. No time estimate is given: there is no measured basis for one.
