# Phase 4 handoff: Claude validation improvements

## First

1. Run the three probe plugins through the portal's Validate (phase-02/VALIDATE-DUMMIES.md), without submitting. The B01 and B02 answers wait on it, and so do BR-PORTAL's date and several confidences.

## Candidates from the evidence review

Each changes a result or adds a rule, so each needs your decision.

| # | Where | Finding |
| - | - | - |
| 1 | B01 | Quoted portal text: hooks of every type are refused without Verified status; only command hooks are checked. The most serious gap. |
| 2 | new | Mods and workflows/ are reported refused without Verified status; no rule looks at them. |
| 3 | B20 | allowed-tools beyond Read, Grep, Glob and LS is reported refused without Verified status, even with no install. |
| 4 | L09 | The checklist blocks only where the plugin loads the link and warns elsewhere; we block all. |
| 5 | B19 | The checklist states it for pinned lockfile servers; we warn for every server. |
| 6 | L19 | A Japanese name mixes scripts and is blocked. |
| 7 | L15 | Inline code is not counted, which the checklist does not say. |
| 8 | L08 | Other content-rewriting attributes are not checked. |
| 9 | B10 | The refusal is stated for Verified organizations; we give it to everyone. |
| 10 | B11, L28 | Held in the checklist, reported refused. |
| 11 | L17 | One publisher reports the icon field itself flagged, and the default file with no field accepted. The fix text and the fixed copy set the field. |
| 12 | new | Reported portal findings with no rule: a missing privacy policy link, and fetching a file at run time, data included. Monitors are reported refused. |
| 13 | L14 | Quoted portal text lists ICO as an accepted image; we hold it. |
| 14 | L21 | An https bundle under mcpServers is allowed by the reference and reported by us. |
| 15 | L29 | Top-level themes and monitors load with a warning; we call them unrecognized. |

## About Verified status

Not a code item, but it bears on your own listing. The publishing page says to request it under Help and appeals, with a paid plan and a proven domain. In the issue, several people report refusal because there is no registered business; one private individual reports approval.

The thread also mentions `claude plugin validate --profile directory`, for Phase 10.

## What to reuse

A new rule needs: the check with `@rule(...)` yielding `found(key, ...)`, an entry in rules/catalogue.py, a passing and a failing example in tests/test_rule_examples.py, then a new RULESET_VERSION and pin. The tests fail until all are there.
