---
title: Acceptance criteria
summary: Measurable criteria for the finished multi-platform validator and for this Phase 0 delivery.
keywords: [acceptance, criteria, traceability]
status: draft
updated: 2027-01-01
---

# Acceptance criteria

Criteria marked with a question number depend on that answer.

## 1. Preservation

- AC1 Every command in the README today gives the same findings and exit code,
  except the incomplete and usage cases (Q45).
- AC2 All 50 rule ids exist with unchanged meaning unless a CHANGELOG line says
  otherwise.
- AC3 Old JSON keys are present with the same types.
- AC4 The self-check passes.

## 2. Targets

- AC5 `--target` accepts claude, openai, antigravity, gemini-cli (Q48).
- AC6 `--all-targets` reports every package found, each once.
- AC7 `--compatibility` gives one of the four verdicts per platform.
- AC8 A new platform needs no change to the engine's run loop, shown by a test
  that registers a dummy adapter.

## 3. Honesty of results

- AC9 No rule that errored or could not run is reported as passed, and the run
  does not exit 0.
- AC10 Every report lists manual gates and says it does not guarantee approval.
- AC11 Every rule shows source, check date, evidence type and confidence.
- AC12 No blocking rule rests on community or house evidence without a recorded
  decision.
- AC13 An ambiguous folder is reported as ambiguous.

## 4. Safety

- AC14 Nothing from an inspected plugin is executed or imported.
- AC15 The inspected folder is byte-identical after every command.
- AC16 Our scripts import no network module; external validators run only on
  request.
- AC17 No credential is printed in full; `.env` content is never read or copied.

## 5. Quality

- AC18 Python 3.11 and newest, on Windows and Linux, all tests pass, with the
  output recorded.
- AC19 No new dependency outside the standard library; no paid or cloud
  service.
- AC20 Each rule has a triggering and a clean test.

## 6. Standalone product (amendment of 2027-01-01)

- AC21 `submitready check` works after a pip or pipx install, from any folder,
  without prompts.
- AC22 The Python API and the command line give the same findings; no interface
  holds rules of its own.
- AC23 The JSON output names its schema, tool and rule-set versions, and a
  schema test fails when a field changes type.
- AC24 The report keeps publishing eligibility apart from the technical verdict
  and never implies approval.

AC21 to AC24 were met in Phase 2 (2027-01-02), pipx on Windows only; evidence in
phase-02/TEST-RESULTS.md.

## 7. Phase 0

| required by the brief | where |
|-|-|
| repository audit, Claude couplings, reusable parts, debt, missing tests | [00](00-EXISTING-AUDIT.md) sections 1, 3 to 6 |
| test run and baseline | 00 section 2 |
| portal findings review | 00 section 8 |
| platform research with URLs, dates, evidence kinds | [01](01-PLATFORM-RESEARCH.md), [09](09-SOURCE-REGISTRY.md) |
| architecture components | [02](02-ARCHITECTURE.md), [03](03-RULE-ENGINE.md) |
| CLI, backward compatibility, exit codes | 02 sections 6 to 8 |
| rule metadata | 03 section 1 |
| test plan and repository candidates | [05](05-TESTING-STRATEGY.md) |
| phases with prerequisites, files, tests, rollback | [06](06-IMPLEMENTATION-ROADMAP.md) |
| decisions with A to D options, risks, research | [07](07-RISKS-AND-DECISIONS.md) |
| compatibility matrix | [04](04-COMPATIBILITY-MATRIX.md) |
| no production change | the branch diff holds only this folder |

Partial, stated plainly: rejection processes, developer verification and
privacy requirements are UNKNOWN for Antigravity and Gemini CLI; the Claude
directory terms and OpenAI's remote-server review page were downloaded but not
analysed.
