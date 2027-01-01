# Phase 3 implementation report

Date: 2027-01-02. Branch feature/multi-platform-validation.

## Commits

| Commit | What |
| - | - |
| a56592b, 34546dc | Phase 2 correction. Pushed; GitHub CI run 53188297463 passed (Python 3.11 and 3.13, 272 tests). |
| 8bb0ce7 | Phase 3: evidence, sources, freshness, keys, metadata, schema 1.1, tests. |
| 0893b05 | Saved-report test gets a fixed date. |
| 5e90070 | Reports. |
| 3bc45cb | Corrections from a second pass: disagreeing sources marked, ratings and publisher levels fixed, rest of the evidence read. |
| 4532cf6 | Reports brought up to date. Pushed with 8bb0ce7 onward on 2027-01-02; CI run 53192017938 passed. |

## Done

- **Confidence:** high, medium, low, unknown, set by hand on all 53 rules (26, 22, 5, 0). Criteria in EVIDENCE-POLICY.md.
- **Evidence:** six types, several links per rule, per-finding override with its own type and confidence.
- **Sources:** 7 registered, each with the fields asked for; the rule lists are derived from the rules.
- **Freshness:** 30, 90, 180 days, configurable; visible when stale; no verdict change unless `--strict-freshness`.
- **Finding ids:** every check states a key; a test rewrites every message and gets the same ids.
- **Metadata:** rules/catalogue.py. Title, result, first source and fix text stay with the check; the three old tables (EVIDENCE, ACTIONS, AUTOMATIC) are gone.
- **Tests per rule:** one passing and one failing example for each of the 53.
- **Schema 1.1**, ruleset 2027.01.02, 1.0 fields unchanged.

## Design choices to accept or change

1. Metadata lives in one catalogue file, not in the 53 decorators, because layout.py and behaviour.py are already over the 400-line budget (now 661 and 660).
2. Strict mode returns 4 (incomplete), the existing meaning "not a pass", rather than a new code.
3. The key is hashed into the id; it is not shown in the report.
4. `evidence_type` keeps the 1.0 words; the exact type is in the new `evidence` list.
5. Registry holds only sources a rule rests on.
6. Generated pages (RULE-METADATA.md, SOURCE-REGISTRY.md) are not checked by a test, because docs/multiplatform is to be left out of main (Q59 a). Regenerate them when rules or sources change.

## What the evidence review found

Nothing below was changed in behaviour. It is listed for Phase 4 in PHASE-04-HANDOFF.md.

- Publishers report refusals the checklist does not state (B01, B02, B11, L28).
- **Portal text that publishers quote says the hook rule covers hooks of every type. B01 checks command hooks only, so a plugin with a prompt, HTTP or mcp_tool hook passes B01.** Left as it is, as you instructed, until the probe results.
- One publisher reports that the portal flagged the `icon` field itself; L17 advises setting it and the fixed copy sets it.
- SubmitReady is stricter than its source in L09 and B19, and probably looser or silent elsewhere (mods, workflows, allowed-tools).
- Some findings labelled official were our own or our inference; their labels are corrected (MIGRATION-GUIDE.md).

## Files

`git diff --stat 34546dc..HEAD` lists them. New: submitready/core/evidence.py, submitready/core/sources.py, submitready/rules/catalogue.py, examples/migrate_ids.py, tests/test_evidence.py, tests/test_rule_examples.py, tests/schema_1_0.json. Changed: engine, contract, report, api, cli, the five rule modules, the schema, README.md, CHANGELOG.md and tests.

## A local copy of the documents

The branch `records/multiplatform-docs` (local, not pushed) points at the last commit of Phase 3, so the documents stay reachable if the feature branch is rewritten.

## Rollback

`git revert --no-edit 3bc45cb 5e90070 0893b05 8bb0ce7` returns to the corrected Phase 2 (any later commit that only records reports goes first). Rehearsed in a scratch clone: 272 tests pass. Callers would see ids change back.
