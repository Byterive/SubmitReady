# Phase 3 review

For an independent reviewer without access to the repository. Written 2027-01-02 at 4532cf6, branch feature/multi-platform-validation.

## Requirement trace

| Requirement | State | Evidence |
| - | - | - |
| Phase 2 correction: --out protects both folders, six kinds of test | done | a56592b; tests/test_output_and_paths.py |
| Remaining issues: ignored folders, command types, masked paths, odd bytes | done | a56592b; same tests |
| Suite, push, CI; no merge | done | 34546dc; CI run 53188297463 passed |
| Documents preserved | done | on the pushed branch; also a local branch records/multiplatform-docs |
| 1 Confidence enumeration with criteria | done | EVIDENCE-POLICY.md; test_evidence.MetadataTest |
| 2 Evidence types, several per rule, per-finding override | done | core/evidence.py; RULE-METADATA.md |
| 3 Source registry with nine fields; offline | done | core/sources.py; SOURCE-REGISTRY.md; test_evidence.SourceTest. Platform list holds only Claude and SubmitReady so far |
| 4 Freshness 30/90/180, visible, strict mode | done | FRESHNESS-POLICY.md; test_evidence.FreshnessTest |
| 5 Explicit keys; stable ids; migration documented | done | test_evidence.KeyTest; test_contract.FindingIdTest; MIGRATION-GUIDE.md. Across operating systems: the same pinned ids pass on Windows and Linux |
| 6 Fourteen metadata items per rule; duplicate tables removed | done | rules/catalogue.py; title, result and fix text stay with the check |
| 7 Schema 1.1, ruleset version, old fields kept | done | tests/schema_1_0.json |
| 8 The ten listed test areas | done | test_evidence.py, test_rule_examples.py, test_contract.py |
| 8 Review every rule for evidence accuracy | done with limits | 53 compared; portal-based ones could not be re-observed; MCP documentation not read |
| 9 Ten documents | done | this folder |
| B01/B02 policy unchanged; nothing published, submitted or merged | done | results and severities unchanged |

---

## Phase 3 implementation report

Date: 2027-01-02. Branch feature/multi-platform-validation.

### Commits

| Commit | What |
| - | - |
| a56592b, 34546dc | Phase 2 correction. Pushed; GitHub CI run 53188297463 passed (Python 3.11 and 3.13, 272 tests). |
| 8bb0ce7 | Phase 3: evidence, sources, freshness, keys, metadata, schema 1.1, tests. |
| 0893b05 | Saved-report test gets a fixed date. |
| 5e90070 | Reports. |
| 3bc45cb | Corrections from a second pass: disagreeing sources marked, ratings and publisher levels fixed, rest of the evidence read. |
| 4532cf6 | Reports brought up to date. Pushed with 8bb0ce7 onward on 2027-01-02; CI run 53192017938 passed. |

### Done

- **Confidence:** high, medium, low, unknown, set by hand on all 53 rules (26, 22, 5, 0). Criteria in EVIDENCE-POLICY.md.
- **Evidence:** six types, several links per rule, per-finding override with its own type and confidence.
- **Sources:** 7 registered, each with the fields asked for; the rule lists are derived from the rules.
- **Freshness:** 30, 90, 180 days, configurable; visible when stale; no verdict change unless `--strict-freshness`.
- **Finding ids:** every check states a key; a test rewrites every message and gets the same ids.
- **Metadata:** rules/catalogue.py. Title, result, first source and fix text stay with the check; the three old tables (EVIDENCE, ACTIONS, AUTOMATIC) are gone.
- **Tests per rule:** one passing and one failing example for each of the 53.
- **Schema 1.1**, ruleset 2027.01.02, 1.0 fields unchanged.

### Design choices to accept or change

1. Metadata lives in one catalogue file, not in the 53 decorators, because layout.py and behaviour.py are already over the 400-line budget (now 661 and 660).
2. Strict mode returns 4 (incomplete), the existing meaning "not a pass", rather than a new code.
3. The key is hashed into the id; it is not shown in the report.
4. `evidence_type` keeps the 1.0 words; the exact type is in the new `evidence` list.
5. Registry holds only sources a rule rests on.
6. Generated pages (RULE-METADATA.md, SOURCE-REGISTRY.md) are not checked by a test, because docs/multiplatform is to be left out of main (Q59 a). Regenerate them when rules or sources change.

### What the evidence review found

Nothing below was changed in behaviour. It is listed for Phase 4 in PHASE-04-HANDOFF.md.

- Publishers report refusals the checklist does not state (B01, B02, B11, L28).
- **Portal text that publishers quote says the hook rule covers hooks of every type. B01 checks command hooks only, so a plugin with a prompt, HTTP or mcp_tool hook passes B01.** Left as it is, as you instructed, until the probe results.
- One publisher reports that the portal flagged the `icon` field itself; L17 advises setting it and the fixed copy sets it.
- SubmitReady is stricter than its source in L09 and B19, and probably looser or silent elsewhere (mods, workflows, allowed-tools).
- Some findings labelled official were our own or our inference; their labels are corrected (MIGRATION-GUIDE.md).

### Files

`git diff --stat 34546dc..HEAD` lists them. New: submitready/core/evidence.py, submitready/core/sources.py, submitready/rules/catalogue.py, examples/migrate_ids.py, tests/test_evidence.py, tests/test_rule_examples.py, tests/schema_1_0.json. Changed: engine, contract, report, api, cli, the five rule modules, the schema, README.md, CHANGELOG.md and tests.

### A local copy of the documents

The branch `records/multiplatform-docs` (local, not pushed) points at the last commit of Phase 3, so the documents stay reachable if the feature branch is rewritten.

### Rollback

`git revert --no-edit 3bc45cb 5e90070 0893b05 8bb0ce7` returns to the corrected Phase 2 (any later commit that only records reports goes first). Rehearsed in a scratch clone: 272 tests pass. Callers would see ids change back.

---

## Phase 3 test results

Run on 2027-01-02. Command: `python -m unittest discover -s tests -t .`

| Environment | Before (34546dc) | After (3bc45cb) |
| - | - | - |
| Windows 11, Python 3.14 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Windows 11, Python 3.13.17 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Windows 11, Python 3.11.9 | 272 OK, 6 skipped | 410 OK, 6 skipped |
| Linux (WSL Ubuntu), Python 3.14 | 272 OK, 4 skipped | 410 OK, 4 skipped |

Also:

| Check | Result |
| - | - |
| Self-check `python -I scripts/preflight.py . --verified` | ready: nothing blocks or holds (B21 warnings on documents) |
| The suite with the date set to 2030-01-01 (at 8bb0ce7) | 408, no failures |
| pip install, upgrade, uninstall, reinstall (Windows, at 8bb0ce7) | ok, 53 rules, schema 1.1 |
| pipx the same (Windows, at 8bb0ce7) | ok |
| Reports checked with the jsonschema library | 7 of 7 valid |
| A copy from `git archive`, nothing installed (at 8bb0ce7) | runs |
| Rollback of all four Phase 3 commits | 272 OK |
| Migration of 18 real findings from 34546dc | all matched |

New tests: tests/test_rule_examples.py (106) and tests/test_evidence.py (30), plus frozen-schema, digest and migration tests.

Changed tests: the pinned ids and ruleset digest (expected), the saved reports (only the per-finding `checked` date and added source lines), and one test of the removed tables, replaced by metadata tests.

GitHub CI run 53192017938 on 4532cf6 (pushed on 2027-01-02 after approval): passed, 410 tests on Linux with Python 3.11 and 3.13, 3 skipped each, self-check ready.

Not run: macOS; the Linux install lifecycle; the skill in a live Claude session (its file and the script it calls by name are unchanged); the developer portal.

---

## Evidence policy

### Evidence types

| Type | Means |
| - | - |
| official | The platform's own documentation states it. |
| portal_observed | Byterive saw it in the developer portal. |
| community | Other publishers report it. |
| byterive_recommendation | Byterive's advice. Not a marketplace requirement. |
| inferred | SubmitReady's reading of a source that does not say it outright. |
| unknown | No source on record. |

A rule has one or more links, each a source and a type. The first is the rule's own source; the catalogue adds the rest. A single finding can carry its own link in place of the rule's, with its own type and confidence: that is how a house opinion inside an official rule is kept from being reported as official.

### Confidence

Confidence is about SubmitReady's claim: that what the rule reports is what the source says, and matters the way the result says. It is set by hand for each rule, never derived from the source's type.

| Value | Criteria |
| - | - |
| high | A source states the condition and the consequence outright, the check tests it directly, and the source was compared in this review. For a SubmitReady rule: a direct test of a fact about the files. |
| medium | A source states the requirement, but the check is our interpretation or a pattern, or the result we give goes further than the source, or sources conflict. |
| low | Only community reports, or a broad word or pattern list. |
| unknown | No evidence located, or not compared. Also the default for a rule without metadata. |

A source that does not agree with a rule's result is marked `conflicts` on its evidence link. Findings and `rules list` carry the mark, and Markdown reports list it as "Disagrees with the result of ...", never as support.

Enforced by tests: a conflict must be described and its source marked; it rules out high; community or inferred evidence alone rules out high.

### The words reports had before 1.1

`evidence_type` keeps its old values: official becomes official_documentation, community becomes community_report, byterive_recommendation and inferred become submitready_rule. The new `evidence` list carries the exact type.

### What was reviewed on 2027-01-02

- The Claude pages were downloaded again; they were identical to the copies of 2027-01-01. The checklist was read whole. Of the manifest reference, the field table, name rules, listing fields and path rules were read and the rest searched. The build and organization pages were searched for the passages used.
- Issue 7024 has a body and 59 comments; all were read, long ones only for their first 750 to 3000 characters.
- Each rule was compared with the passage it rests on. L24, L28, L30 and B21 keep 2026-12-31 because they rest on the portal report, which only a new Validate run can confirm.

Reading a page does not prove what the portal does.

---

## Freshness policy

These intervals are SubmitReady's own maintenance choice, not a marketplace requirement.

| Kind of source | Days | Sources |
| - | - | - |
| Submission and eligibility policy | 30 | CL-CHECK, CL-ISSUE-7024, BR-PORTAL |
| Technical requirement | 90 | CL-BUILD, CL-ORGSYNC |
| Stable file format reference | 180 | CL-MANIFEST |
| Internal | never | BR-HOUSE |

- A source is stale the day after `last checked + interval`. A source never read is stale.
- A stale source changes no verdict by default. The JSON lists it under `freshness.stale_sources` with the rules that ran on it, each finding carries `stale`, and Markdown and text reports add a section only when something is stale.
- `--strict-freshness` turns an exit code of 0 into 4 (incomplete). It never softens 1 or 2.
- `--review-days policy=60` (repeatable) changes an interval; `--as-of YYYY-MM-DD` sets the day. The API has `review_days`, `as_of` and `strict_freshness`. Nothing in a checked plugin can set them.
- Nothing is looked up online. A date moves only when a person reads the source again, compares its rules, and edits sources.py and catalogue.py.

### First due dates

BR-PORTAL 2027-01-30, CL-CHECK and CL-ISSUE-7024 2027-02-01, CL-BUILD and CL-ORGSYNC 2027-04-02, CL-MANIFEST 2027-07-01. A CI job that uses strict mode starts returning 4 on 2027-01-31 unless the portal report has been read again.

---

## Migration to schema 1.1

### Finding ids changed once

Before, an id was made from the rule, the path and the message with its numbers blanked, so rewording a message changed it. Now it is made from the rule, the path and a key each check states (`<rule>-<12 hex>`, with `-2`, `-3` for findings that share all three). Findings about several files (L28's groups, B17's script list) leave the path out, so adding a file that sorts first keeps the id.

To carry a saved list of accepted findings over, make a 1.0 report (the version before this change) and a 1.1 report of the same unchanged files:

    python examples/migrate_ids.py old.json new.json

It prints `old new` pairs, matched on rule, path, line and message, which did not change in this release. Exit 1 means some old finding had no match. Tried on a plugin with 18 findings: all matched.

Nearly every id changes. A finding whose key is the same as its old wording, such as some B05 ones, can keep its id.

### Other changes a caller may notice

| Field | Change |
| - | - |
| schema_version | 1.1. All 1.0 fields keep their types; tests/schema_1_0.json accepts every report. |
| ruleset_version | 2027.01.02 |
| confidence | was always null, now high, medium, low or unknown |
| checked (per finding) | the rule's last review, mostly 2027-01-02. The top-level `checked` stays 2026-12-31, the oldest. |
| evidence_type, official_source | house and inferred findings inside official rules are now submitready_rule with no official source: L11 archive estimate, L17 path findings, L20 spelling warning, L23 homepage, L25 name mismatch, B09 pinned, B12 plain warning, B13 example and assigned values, B15 hosts note |
| evidence entries | each has `conflicts`: true when that source does not agree with the result |
| verdict | a hold that is Byterive's own is counted by its evidence, not by the rule's source |
| evidence, stale, freshness | new |
| Markdown "Sources" | lists every source behind the findings shown |

Severities, results and exit codes are unchanged, except that `--strict-freshness` (off by default) can return 4.

A rule written against the engine by another program still registers with `engine.rule(id, title, result, source, fix)` and can yield a string or a tuple; without metadata its confidence is unknown, and its findings are told apart only by path.

---

## Remaining issues

### Evidence

- B01 and B02 rest on community reports, confidence low, until the probe plugins are run through Validate (VALIDATE-DUMMIES.md in phase-02).
- The portal report behind L24, L28, B21 and part of L17, L29 and L30 is one run from 2026-12-31. It falls due 2027-01-30.
- The policy checklist falls due 2027-02-01. A CI job with `--strict-freshness` returns 4 from 2027-01-31.
- The MCP documentation that the checklist points to for B05 was not read.
- Confidence values are one reviewer's judgement.
- Until Phase 4, B01 passes hooks that are not commands, against what publishers report.

### Code

- rules/layout.py (661 lines) and rules/behaviour.py (660) are over the 400-line budget. Splitting them needs your approval.
- A finding's id moves when its key's subject changes: a hook command edited, a server renamed.
- Findings that share rule, path and key are numbered in order, so removing the first renumbers the rest.
- `rules list` has no text form of the new metadata; use `--format json`.
- The evidence registry is in the code, so updating a date needs a new release.

### Repository

- Text in the repository is about 880 KiB against the directory's 500 KiB limit for publishers without Verified status, mostly documents. Q59 a (leave docs/multiplatform out of main) applies at merge; CLI-REFERENCE.md and JSON-CONTRACT.md are user documents that would also be left out.
- The Phase 2 reference documents describe schema 1.0. MIGRATION-GUIDE.md states what changed.

---

## Phase 4 handoff: Claude validation improvements

### First

1. Run the three probe plugins through the portal's Validate (phase-02/VALIDATE-DUMMIES.md), without submitting. The B01 and B02 answers wait on it, and so do BR-PORTAL's date and several confidences.

### Candidates from the evidence review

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

### About Verified status

Not a code item, but it bears on your own listing. The publishing page says to request it under Help and appeals, with a paid plan and a proven domain. In the issue, several people report refusal because there is no registered business; one private individual reports approval.

The thread also mentions `claude plugin validate --profile directory`, for Phase 10.

### What to reuse

A new rule needs: the check with `@rule(...)` yielding `found(key, ...)`, an entry in rules/catalogue.py, a passing and a failing example in tests/test_rule_examples.py, then a new RULESET_VERSION and pin. The tests fail until all are there.

---

## Source registry

Generated from submitready/core/sources.py. The rule lists are derived from the rules.

### CL-CHECK: Plugin pre-submission checklist

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/pre-submission-checklist |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 30 days (policy), due 2027-02-01 |
| Rules (45) | B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, L01, L02, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, L15, L16, L18, L19, L20, L21, L22, L24, L25, L26, L27, L28 |
| Notes and conflicts | Calls a lockfile install and a local server file held; portal reports say they are refused without Verified status. |

### CL-MANIFEST: Plugin manifest reference

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://code.claude.com/docs/en/plugins/manifest-reference |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 180 days (format), due 2027-07-01 |
| Rules (6) | L17, L18, L21, L23, L29, L30 |
| Notes and conflicts | none |

### CL-BUILD: Build a plugin

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/build |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 90 days (technical), due 2027-04-02 |
| Rules (1) | L03 |
| Notes and conflicts | States what installs on each app, not what the directory refuses. |

### CL-ORGSYNC: Distribute plugins to your organization

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/org-sync |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 90 days (technical), due 2027-04-02 |
| Rules (1) | L03 |
| Notes and conflicts | About organization settings, not the public directory. |

### CL-ISSUE-7024: Issue 7024: how can an organization become Verified?

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://github.com/anthropics/claude-plugins-official/issues/7024 |
| Evidence type | community |
| Last checked | 2027-01-02 |
| Review interval | 30 days (policy), due 2027-02-01 |
| Rules (4) | B01, B02, B11, L28 |
| Notes and conflicts | Publishers quote portal refusals that the checklist does not state, including that the rule on hooks covers hooks of every type. One relays a support reply saying mcp_tool hooks limits are undocumented. Others report verification refused without a registered business. |

### BR-PORTAL: Byterive's own Validate report

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.ai/directory/manage |
| Evidence type | portal_observed |
| Last checked | 2026-12-31 |
| Review interval | 30 days (policy), due 2027-01-30 |
| Rules (6) | B21, L17, L24, L28, L29, L30 |
| Notes and conflicts | One report, of one plugin, by an organization without Verified status. Needs the portal to read again. |

### BR-HOUSE: SubmitReady house rules

| Field | Value |
| - | - |
| Platform | submitready |
| URL | none (internal) |
| Evidence type | byterive_recommendation |
| Last checked | 2027-01-02 |
| Review interval | never stale |
| Rules (2) | L31, L32 |
| Notes and conflicts | Byterive's own advice. Not a marketplace requirement. |

### Not in the registry

docs/multiplatform/09-SOURCE-REGISTRY.md also lists pages that no rule rests on (the directory policy, the publishing and submission pages, pages of other platforms). They were not added: a source with no rule would go stale and could fail a strict run for nothing. The policy page was downloaded on 2027-01-02 and no rule was derived from it.

---

## Rule metadata

Generated from `submitready rules list --format json`, ruleset 2027.01.02. Edit submitready/rules/catalogue.py, not this page.

53 rules. Confidence: high 26, medium 22, low 5, unknown 0. First evidence: official 44, portal_observed 5, community 2, byterive_recommendation 2.

Every rule applies to platform `claude` and manifest version `any` (a Claude plugin.json carries no schema version). Publisher level is `all` except L28 (`not_verified`). Test references are `test_rule_examples.RuleExamples.test_<id>_passes` and `_fails`.

| ID | Result | Category | Confidence | Evidence (source: type) | Verified | Automatic fix | Action |
| - | - | - | - | - | - | - | - |
| B01 | Blocks | hooks | low | CL-ISSUE-7024: community, CL-CHECK: official | 2027-01-02 | no | remove |
| B02 | Blocks | mcp | low | CL-ISSUE-7024: community, CL-CHECK: official | 2027-01-02 | no | replace |
| B03 | Blocks | hooks | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B04 | Blocks | hooks | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B05 | Blocks | mcp | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B06 | Held for review | mcp | high | CL-CHECK: official | 2027-01-02 | no | replace |
| B07 | Held for review | mcp | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B08 | Held for review | hooks | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B09 | Blocks | packages | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B10 | Will be refused | packages | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B11 | Held for review | packages | medium | CL-CHECK: official, CL-ISSUE-7024: community | 2027-01-02 | no | review |
| B12 | Held for review | packages | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B13 | Blocks | credentials | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B14 | Held for review | credentials | medium | CL-CHECK: official | 2027-01-02 | no | review |
| B15 | Warning | disclosure | low | CL-CHECK: official | 2027-01-02 | no | edit |
| B16 | Held for review | files | medium | CL-CHECK: official | 2027-01-02 | no | replace |
| B17 | Warning | disclosure | low | CL-CHECK: official | 2027-01-02 | no | edit |
| B18 | Blocks | hooks | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B19 | Warning | mcp | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B20 | Blocks | packages | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B21 | Warning | policy | low | BR-PORTAL: portal_observed | 2026-12-31 | no | edit |
| L01 | Blocks | layout | high | CL-CHECK: official | 2027-01-02 | no | add |
| L02 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L03 | Blocks | layout | medium | CL-BUILD: official, CL-ORGSYNC: official | 2027-01-02 | conditional | move |
| L04 | Blocks | files | high | CL-CHECK: official | 2027-01-02 | yes | remove |
| L05 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L06 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L07 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | move |
| L08 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | conditional | edit |
| L09 | Blocks | files | medium | CL-CHECK: official | 2027-01-02 | conditional | replace |
| L10 | Validation stops | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L11 | Validation stops | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L12 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | review |
| L13 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L14 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L15 | Blocks | documentation | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L16 | Blocks | documentation | high | CL-CHECK: official | 2027-01-02 | no | add |
| L17 | Warning | manifest | medium | CL-MANIFEST: official, BR-PORTAL: portal_observed | 2027-01-02 | conditional | edit |
| L18 | Blocks | manifest | medium | CL-CHECK: official, CL-MANIFEST: official | 2027-01-02 | no | edit |
| L19 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L20 | Blocks | manifest | high | CL-CHECK: official | 2027-01-02 | no | edit |
| L21 | Blocks | manifest | high | CL-CHECK: official, CL-MANIFEST: official | 2027-01-02 | no | edit |
| L22 | Warning | manifest | high | CL-CHECK: official | 2027-01-02 | no | edit |
| L23 | Warning | manifest | medium | CL-MANIFEST: official | 2027-01-02 | no | edit |
| L24 | Will be refused | files | medium | BR-PORTAL: portal_observed, CL-CHECK: official | 2026-12-31 | no | edit |
| L25 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L26 | Blocks | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L27 | Warning | manifest | high | CL-CHECK: official | 2027-01-02 | conditional | edit |
| L28 | Blocks | files | medium | BR-PORTAL: portal_observed, CL-CHECK: official, CL-ISSUE-7024: community | 2026-12-31 | no | remove |
| L29 | Warning | manifest | high | BR-PORTAL: portal_observed, CL-MANIFEST: official | 2027-01-02 | no | review |
| L30 | Warning | manifest | medium | BR-PORTAL: portal_observed, CL-MANIFEST: official | 2026-12-31 | no | review |
| L31 | Held for review | files | high | BR-HOUSE: byterive_recommendation | 2027-01-02 | yes | remove |
| L32 | Held for review | configuration | high | BR-HOUSE: byterive_recommendation | 2027-01-02 | no | edit |

### Descriptions, conflicts and limits

- **B01** The plugin has a command hook. *Conflict:* The checklist does not list command hooks as refused; publishers report that the portal refuses them. *Limit:* Portal text that publishers quote says the rule covers hooks of every type. SubmitReady checks command hooks only, so a prompt, HTTP or mcp_tool hook passes this rule. Awaits Byterive's own Validate run.
- **B02** The plugin has an MCP server that runs on the user's machine. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status. *Limit:* Awaits Byterive's own Validate run.
- **B03** A hook or server command uses another variable, a substitution, a wildcard or an inline program. *Limit:* Wildcards are found by pattern, so an argument holding ? or * can be flagged.
- **B04** A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.
- **B05** An MCP server entry is invalid or its remote address is not https.
- **B06** An MCP server is declared as a .mcpb or .dxt bundle.
- **B07** An MCP server starts through a shell or a package script.
- **B08** A hook or server runs something the validator may not follow. *Limit:* An approximation: variables and substitutions inside scripts are not checked.
- **B09** A launcher runs a package that is unpinned, or pinned without Verified status. *Limit:* That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.
- **B10** Something the plugin runs installs packages or fetches code. *Limit:* The checklist states the refusal for Verified organizations; applying it to all is our reading.
- **B11** A root lockfile makes Claude Code install packages. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status.
- **B12** A package-manager settings file is in the plugin. *Limit:* The file's name decides; its content is not read for a registry or proxy setting.
- **B13** A file or server header holds what looks like a credential. *Limit:* Found by pattern: it can miss a secret and can flag one that is not real.
- **B14** The plugin reads a credential from the user's environment and sends it. *Limit:* Found by pattern.
- **B15** Code uses the network and the README does not say so. *Limit:* Judged by a list of words in the README.
- **B16** Code looks minified. *Limit:* The line-length limits are ours.
- **B17** The README does not name a script, hook or server. *Limit:* Naming each script file is Byterive's advice; the checklist asks to describe what runs.
- **B18** hooks/hooks.json is invalid or an HTTP hook is not https. *Limit:* Hook event and type names are not checked.
- **B19** A server sets an environment variable that changes how packages run. *Limit:* The checklist says this for pinned lockfile servers; SubmitReady warns for every server.
- **B20** A skill or command pre-approves more than read tools beside an install.
- **B21** Text holds words the directory's policy check may match. *Limit:* The word patterns are rebuilt from one report.
- **L01** The folder has no .claude-plugin/plugin.json.
- **L02** plugin.json is not one readable JSON object. *Limit:* The checklist names syntax errors only in passing; that they block is our reading.
- **L03** The plugin has a top-level bin/ folder. *Limit:* The pages state that it stops installation on claude.ai and Cowork; that the directory blocks it is our reading. One publisher reports it refused as a Verified-only item.
- **L04** A macOS or Windows system file is in the plugin.
- **L05** A file name is not valid on both Windows and macOS.
- **L06** Two names differ only by capital letters.
- **L07** A folder on the path to the plugin has characters outside letters, digits, dots, hyphens and underscores. *Limit:* The portal path's capitals are not checked.
- **L08** A .gitattributes file sets export-ignore, export-subst or a filter. *Limit:* Other attributes that rewrite contents are not checked.
- **L09** A symbolic link, junction, submodule or Git LFS pointer is committed. *Limit:* The checklist blocks only where the plugin loads the entry and warns elsewhere; SubmitReady blocks every one.
- **L10** A file is 5 MiB or larger.
- **L11** The repository is too large or holds too many files and folders. *Limit:* The 50 MiB archive limit is estimated from unpacked size.
- **L12** A file that is not an image or font is 256 KiB or larger.
- **L13** The plugin has more than 512 files.
- **L14** A file is not text, a whole PNG, JPEG, GIF or WebP image, or a font. *Limit:* Portal text quoted in the community issue lists ICO among accepted images; the checklist holds .ico, so that finding is rated medium.
- **L15** There is no README of at least 40 words outside code. *Limit:* SubmitReady also leaves out inline code, which the checklist does not mention.
- **L16** There is no LICENSE file and no license field.
- **L17** The listing icon is missing, unreadable, not square or not where expected. *Limit:* The reference asks for an image path. That a missing or non-square icon matters is Byterive's advice; the expected location comes from one portal report. One publisher reports that the portal flagged the icon field itself and accepted only .claude-plugin/icon.png with no field.
- **L18** The plugin name breaks the pattern, is reserved or is only generic words. *Limit:* The list of generic words is SubmitReady's own.
- **L19** displayName or author.name holds invisible characters or mixes writing systems. *Limit:* Mixed scripts are judged by Unicode names, so a name in Japanese can be flagged.
- **L20** A component key is misspelled or sits inside experimental.
- **L21** A component path climbs out, is absolute or does not start with ./. *Limit:* The reference lets mcpServers name an https:// bundle; SubmitReady still reports it, rated medium.
- **L22** description, version or author is not set.
- **L23** A listing link is not https. *Limit:* The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our choice of result.
- **L24** Code names a bundled image or font. *Conflict:* The checklist says held; the portal report refused it without Verified status.
- **L25** A skill, command or agent has front matter that is missing, broken or has no text description. *Limit:* SubmitReady reads a simple subset of YAML.
- **L26** A component folder or file is not spelled as Claude Code expects.
- **L27** plugin.json names hooks/hooks.json, which loads by itself.
- **L28** A file type or size the portal accepted only from Verified organizations. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status. *Limit:* The categories are rebuilt from one report; portal text quoted in the community issue matches them.
- **L29** plugin.json has a field Claude Code does not recognize.
- **L30** plugin.json has the icon field, which only the directory reads. *Limit:* The reference says claude plugin validate (2.1.281 on) does not report this field, so the warning rests on the portal report alone.
- **L31** An environment file, found by its name and never opened.
- **L32** A configuration file the plugin names is missing, unreadable, unsupported or invalid.

The fix text of each rule is in `rules list`; it is not repeated here.

---

## Code diff, 34546dc..4532cf6

Left out: the frozen 1.0 schema copy and the saved reports.

````diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 8842d5b..bce39f7 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -27,6 +27,13 @@
 - HTTP hook headers, and server headers, env and args, of the wrong type are
   reported instead of crashing a rule or passing unread.
 - Broken, missing or unusable configuration files are reported (L32).
+- Every rule declares a category, description, confidence, evidence and tests;
+  sources are registered with the day they were read and a review interval.
+  Stale evidence is listed; `--strict-freshness` makes it stop a pass.
+- JSON schema 1.1 and rules 2027.01.02. Finding ids no longer depend on the
+  wording of a message. They changed once: `examples/migrate_ids.py` matches old
+  to new. Confidence is now filled in, and a few findings that are SubmitReady's
+  advice or inference are no longer labelled as official.
 - Git is run by its full path, never from the folder being checked, and `GIT_*`
   variables from the caller are ignored.
 - Commands and URLs in findings are masked before they are shown.
diff --git a/README.md b/README.md
index 7a4709c..e526992 100644
--- a/README.md
+++ b/README.md
@@ -76,6 +76,20 @@ reported as a warning, so check by hand that they hold placeholders only.
 The names decide. A secret kept in a file with another name is treated as an
 ordinary file, and a hard link to an environment file is not recognised.
 
+### Evidence and how old it is
+
+Every rule says what it rests on: an official page, Byterive's own portal report,
+a community report, or SubmitReady's own advice, and how confident SubmitReady is
+(`submitready rules list --format json`). Each source has the day it was read and
+a review date: 30 days for submission policies, 90 for technical requirements,
+180 for file formats. These intervals are SubmitReady's own, not a marketplace
+requirement, and nothing is looked up online.
+
+A source past its date is listed in the report and changes no verdict. With
+`--strict-freshness`, a run that would have exited 0 exits 4 instead.
+`--review-days policy=60` changes an interval and `--as-of 2027-03-01` judges on
+another day.
+
 ## What it runs, reads and writes
 
 Everything runs on your computer and nothing is sent anywhere. These scripts
@@ -87,9 +101,12 @@ being checked.
 - **scripts/build_pyz.py:** makes one file, submitready.pyz, holding the package.
 - **submitready/api.py:** the Python API that the command line and other programs use.
 - **submitready/core/contract.py:** versions, finding ids and the shape of the JSON report; the schema is in submitready/schema/.
-- **examples/:** check_plugin.py, check_plugin.js, check_plugin.sh and fix_loop.py show other projects calling SubmitReady. Nothing runs them on its own.
+- **examples/:** check_plugin.py, check_plugin.js, check_plugin.sh and fix_loop.py show other projects calling SubmitReady, and migrate_ids.py carries finding ids saved by an earlier version over to the current ones. Nothing runs them on its own.
 - **submitready/cli.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
-- **submitready/core/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
+- **submitready/core/engine.py:** the rule engine: rule ids, results, finding keys and check statuses.
+- **submitready/core/sources.py:** every source a rule rests on, and the day it was read.
+- **submitready/core/evidence.py:** evidence types, confidence, review dates and the metadata checks.
+- **submitready/rules/catalogue.py:** each rule's category, description, confidence, evidence and tests.
 - **submitready/core/context.py:** reads files for the rules and records anything that could not be read.
 - **submitready/core/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
 - **submitready/rules/layout.py:** layout, manifest, name, README, licence, icon and file rules.
@@ -120,7 +137,7 @@ needs your decision, and the report says how to fix it.
 
 ## Where the rules come from
 
-The rules follow these pages, read on 31 December 2026, summarised in our own words:
+The rules follow these pages, compared on 2 January 2027 and summarised in our own words. The rules that rest on the portal report keep its date, 31 December 2026:
 
 - [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
 - [Plugins reference: manifest fields](https://code.claude.com/docs/en/plugins/manifest-reference)
diff --git a/examples/migrate_ids.py b/examples/migrate_ids.py
new file mode 100644
index 0000000..6f2a6be
--- /dev/null
+++ b/examples/migrate_ids.py
@@ -0,0 +1,43 @@
+"""Match the finding ids of a schema 1.0 report to those of a 1.1 report of the same files.
+
+usage: python migrate_ids.py OLD.json NEW.json
+
+Ids changed once, when they stopped depending on the wording of the message. This prints one
+"old new" line for each finding found in both, so that a saved list of accepted findings can be
+carried over. It matches on rule, path, line and message, which did not change with the ids: make
+both reports from the same unchanged files, with --format json.
+"""
+import json
+import sys
+
+
+def matching(old, new):
+    """(old id, new id) for each finding in both reports, in the old report's order."""
+    def key(f):
+        return f["rule"], f.get("path"), f.get("line"), f["detail"]
+
+    waiting = {}
+    for f in new["findings"]:
+        waiting.setdefault(key(f), []).append(f["id"])
+    return [(f["id"], waiting[key(f)].pop(0)) for f in old["findings"] if waiting.get(key(f))]
+
+
+def main(argv):
+    if len(argv) != 2:
+        print(__doc__.split("\n\n")[1], file=sys.stderr)
+        return 3
+    reports = []
+    for path in argv:
+        with open(path, encoding="utf-8") as fh:
+            reports.append(json.load(fh))
+    pairs = matching(*reports)
+    for old_id, new_id in pairs:
+        print(old_id, new_id)
+    left = len(reports[0]["findings"]) - len(pairs)
+    if left:
+        print("%d old finding(s) had no match" % left, file=sys.stderr)
+    return 1 if left else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/submitready/api.py b/submitready/api.py
index 960d4f3..4384ca6 100644
--- a/submitready/api.py
+++ b/submitready/api.py
@@ -14,7 +14,7 @@ import importlib.resources
 import json
 import os
 
-from .core import contract, engine, fixcopy, layout, safe_write
+from .core import contract, engine, evidence, fixcopy, layout, safe_write
 from .core import report as reports
 from .core.redact import redact
 from .rules import load as _load_rules
@@ -107,7 +107,7 @@ def _pick_plugin(path, notes):
     return path
 
 
-def _check(path, verified, fix_to, notes, out, replace):
+def _check(path, options, fix_to, notes, out, replace):
     _load_rules()
     try:
         root = _pick_plugin(path, notes)
@@ -116,7 +116,6 @@ def _check(path, verified, fix_to, notes, out, replace):
     if out is not None:
         # Before the copy is made, so that a refused run leaves nothing behind.
         safe_write.check_target(out, read_only=[root] + ([fix_to] if fix_to else []), replace_ok=replace)
-    options = engine.Options(verified=verified)
     result = engine.run(root, options)
     changes = original = None
     if fix_to:
@@ -131,14 +130,17 @@ def _check(path, verified, fix_to, notes, out, replace):
         changes = [redact(c) for c in changes]
     manifest = engine.Context(layout.read_layout(result.root, walk=bool(fix_to)), options).manifest
     notes[:] = [redact(n) for n in notes]
-    return Report(result, manifest, verified, changes, original, root, notes)
+    return Report(result, manifest, options.verified, changes, original, root, notes)
 
 
-def check(path=".", target="claude", verified=False, fix_to=None, report_path=None, replace=False):
+def check(path=".", target="claude", verified=False, fix_to=None, report_path=None, replace=False,
+          as_of=None, review_days=None, strict_freshness=False):
     """Check a plugin folder, or a repository that holds one plugin, and return a Report.
 
     verified: the caller states that the publishing organization has Verified status.
     fix_to: a folder that does not exist yet; a fixed copy is written there and checked.
+    as_of (a date or "YYYY-MM-DD"), review_days ({"policy": 30, ...}), strict_freshness: when a source
+    counts as stale, and whether that stops a pass. See core/evidence.py.
     report_path, replace: where Report.write() will be asked to write, so that a place it would
     refuse is refused before any copy is made.
     """
@@ -148,7 +150,11 @@ def check(path=".", target="claude", verified=False, fix_to=None, report_path=No
         path = os.fspath(path)
         fix_to = None if fix_to is None else os.fspath(fix_to)
         out = None if report_path is None else os.fspath(report_path)
-        return _check(path, verified, fix_to, [], out, replace)
+        try:
+            options = engine.Options(verified, as_of, review_days, strict_freshness)
+        except ValueError as exc:
+            raise InputError(redact("error: %s" % exc)) from None
+        return _check(path, options, fix_to, [], out, replace)
     except InputError:
         raise
     except (OSError, safe_write.RefusedWrite) as exc:
@@ -158,11 +164,27 @@ def check(path=".", target="claude", verified=False, fix_to=None, report_path=No
 
 
 def list_rules():
-    """Every rule, as dicts, in id order."""
-    return [{"id": r.id, "title": r.title, "severity": r.severity, "source": r.source,
-             "evidence_type": engine.EVIDENCE.get(r.source, "unknown"), "last_verified": r.checked, "fix": r.fix,
-             "remediation": {"action": contract.action(r.id), "automatic": engine.AUTOMATIC.get(r.id, "no")}}
-            for r in sorted(_load_rules().values(), key=lambda r: r.id)]
+    """Every rule with its metadata, as dicts, in id order."""
+    rules = []
+    for r in sorted(_load_rules().values(), key=lambda r: r.id):
+        meta = r.meta or {}
+        links = r.links()
+        first = evidence.source(links[0].source)
+        rules.append({
+            "id": r.id, "title": r.title, "severity": r.severity, "source": r.source,
+            "evidence_type": evidence.LEGACY_TYPE[evidence.kind_of(links[0])], "last_verified": r.checked,
+            "fix": r.fix,
+            "remediation": {"action": meta.get("action", "review"), "automatic": meta.get("automatic", "no")},
+            "platform": first.platform if first.platform != "submitready" else "claude",
+            "category": meta.get("category"), "description": meta.get("description"),
+            "publisher_level": meta.get("publisher"),
+            "verified_publisher_effect": meta.get("verified_effect") or None, "manifest_versions": meta.get("manifest_versions"),
+            "confidence": r.confidence,
+            "evidence": [{"source_id": evidence.source(x.source).id, "type": evidence.kind_of(x),
+                          "url": evidence.source(x.source).url, "conflicts": x.conflicts} for x in links],
+            "conflicts": meta.get("conflicts") or None, "notes": meta.get("notes") or None,
+            "tests": {"passing": meta.get("passing_test"), "failing": meta.get("failing_test")}})
+    return rules
 
 
 def versions():
diff --git a/submitready/cli.py b/submitready/cli.py
index 2e88798..6831ea0 100644
--- a/submitready/cli.py
+++ b/submitready/cli.py
@@ -38,6 +38,11 @@ def _check_options(p):
                    help="the publishing organization has Verified status in the developer portal")
     p.add_argument("--fix-to", metavar="NEW_FOLDER",
                    help="write a fixed copy of the plugin to this new folder, then check the copy")
+    p.add_argument("--strict-freshness", action="store_true",
+                   help="exit 4 instead of 0 when a rule's source is past its review date")
+    p.add_argument("--as-of", metavar="YYYY-MM-DD", help="judge freshness on this day instead of today")
+    p.add_argument("--review-days", metavar="KIND=DAYS", action="append", default=[],
+                   help="change a review interval: policy (30), technical (90) or format (180)")
 
 
 def _emit(text, utf8=False):
@@ -91,8 +96,20 @@ def _guarded(run, argv):
         return _fail("error: submitready failed (%s)" % engine.where(exc), argv)
 
 
+def _review_days(values):
+    days = {}
+    for value in values:
+        kind, _, number = value.partition("=")
+        if not number.isdigit():
+            raise UsageError("--review-days takes KIND=DAYS, such as policy=30")
+        days[kind] = int(number)
+    return days
+
+
 def _run_check(args, eligibility):
-    report = api.check(args.plugin, args.target, args.verified, args.fix_to, args.out, args.replace)
+    report = api.check(args.plugin, args.target, args.verified, args.fix_to, args.out, args.replace,
+                       as_of=args.as_of, review_days=_review_days(args.review_days),
+                       strict_freshness=args.strict_freshness)
     for note in report.notes:
         print(note, file=sys.stderr)
     if args.out:
diff --git a/submitready/core/contract.py b/submitready/core/contract.py
index cd7509e..43e6488 100644
--- a/submitready/core/contract.py
+++ b/submitready/core/contract.py
@@ -4,14 +4,13 @@ SCHEMA_VERSION is the shape of the JSON. A new field raises the second number; r
 renaming one, or changing its type, raises the first. RULESET_VERSION changes with the rules.
 """
 import hashlib
-import re
 import unicodedata
 
 from .. import __version__
 from .redact import redact
 
-SCHEMA_VERSION = "1.0"
-RULESET_VERSION = "2027.01.01"
+SCHEMA_VERSION = "1.1"
+RULESET_VERSION = "2027.01.02"
 
 # "passed" means the local checks passed. It says nothing about the publisher or the review.
 BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}
@@ -19,36 +18,16 @@ BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomple
 ELIGIBILITY_REASON = ("SubmitReady checks files only. It has no evidence about the publisher's account, plan, "
                       "role or verification, and a passing result is not a promise of approval.")
 
-# What a fix does to the file a finding names. Rules not listed here need a person to look.
-ACTIONS = {
-    "add": ("L01", "L16"),
-    "edit": ("L02", "L08", "L15", "L17", "L18", "L19", "L20", "L21", "L22", "L23", "L24", "L25", "L27", "L32",
-             "B03", "B04", "B05", "B07", "B08", "B09", "B15", "B17", "B18", "B19", "B20", "B21"),
-    "remove": ("L04", "L10", "L11", "L13", "L14", "L28", "L31", "B01", "B10", "B12", "B13"),
-    "move": ("L03", "L07"),
-    "rename": ("L05", "L06", "L26"),
-    "replace": ("L09", "B02", "B06", "B16"),
-}
-_ACTION = {rule: action for action, rules in ACTIONS.items() for rule in rules}
-
-
-def action(rule_id):
-    return _ACTION.get(rule_id, "review")
-
-
-def _normal(text):
-    """Text with free-standing numbers blanked, so that a line or size change keeps the id."""
-    return re.sub(r"(?<![\w.-])\d+(?![\w-])", "#", unicodedata.normalize("NFC", text))
-
-
 def assign_ids(findings):
-    """An id from the rule, the path inside the plugin and the rule's own key (else the redacted detail).
+    """An id from the rule, the path inside the plugin and the rule's own key. No wording goes in.
 
-    Nothing from outside the plugin goes in, so the same plugin gives the same ids anywhere.
+    Nothing from outside the plugin goes in either, so the same plugin gives the same ids anywhere.
+    A finding about several files leaves the path out. Findings that share all three are numbered.
     """
     seen = {}
     for f in findings:
-        parts = (f.rule.id, unicodedata.normalize("NFC", f.path or ""), f.key or _normal(f.detail))
+        path = "" if f.group else unicodedata.normalize("NFC", f.path or "")
+        parts = (f.rule.id, path, unicodedata.normalize("NFC", f.key))
         digest = hashlib.sha256("\0".join(parts).encode("utf-8", "surrogatepass")).hexdigest()[:12]
         base = "%s-%s" % (f.rule.id, digest)
         seen[base] = seen.get(base, 0) + 1
@@ -98,6 +77,7 @@ def document(result, manifest, verified):
         # What the caller told SubmitReady. Not checked, and not evidence of eligibility.
         "assumptions": [{"name": "verified_status", "stated_by": "caller"}] if verified else [],
         "summary": summary(result.check_counts()),
-        "revalidate": {"command": command + (["--verified"] if verified else []), "note": note},
+        "revalidate": {"command": command + (["--verified"] if verified else [])
+                       + (["--strict-freshness"] if result.freshness.strict else []), "note": note},
     })
     return data
diff --git a/submitready/core/engine.py b/submitready/core/engine.py
index 80788a3..0185873 100644
--- a/submitready/core/engine.py
+++ b/submitready/core/engine.py
@@ -9,11 +9,13 @@ A status says how far a check ran; a finding's result says how serious the
 problem is. A check that crashed or could not read what it needs is never
 counted as passed.
 """
+import collections
 import os
 import re
 import traceback
 
 from . import contract
+from . import evidence
 from . import layout
 from .context import Context
 from .redact import mask, redact  # noqa: F401  (rules import mask from here)
@@ -42,20 +44,12 @@ SRC_ORG_SYNC = "https://claude.com/docs/plugins/org-sync"
 SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issues/7024"
 SRC_HOUSE = "submitready house rule"
 SRC_VALIDATE = "developer portal Validate report"
-# What kind of evidence stands behind a rule, by its source.
-EVIDENCE = {
-    SRC_CHECKLIST: "official_documentation",
-    SRC_MANIFEST: "official_documentation",
-    SRC_BUILD: "official_documentation",
-    SRC_ORG_SYNC: "official_documentation",
-    SRC_VALIDATE: "portal_observed",
-    SRC_VERIFIED_ISSUE: "community_report",
-    SRC_HOUSE: "submitready_rule",
-}
+# Rule id -> metadata. rules/__init__.py fills it before a rule registers.
+CATALOGUE = {}
 
 
 class Rule:
-    def __init__(self, rule_id, title, severity, source, fix, check, checked=CHECKED, applies=None):
+    def __init__(self, rule_id, title, severity, source, fix, check, checked=None, applies=None, meta=None):
         if severity not in RANK:
             raise ValueError("unknown result %r for rule %s" % (severity, rule_id))
         self.id = rule_id
@@ -64,33 +58,64 @@ class Rule:
         self.source = source
         self.fix = fix
         self.check = check
-        self.checked = checked
+        self.meta = meta
+        self.checked = checked or (meta or {}).get("verified") or CHECKED
         self.applies = applies
 
+    @property
+    def confidence(self):
+        return (self.meta or {}).get("confidence", "unknown")
+
+    def links(self):
+        """The evidence behind the rule: its source first, then what the catalogue adds."""
+        return [evidence.Basis(self.source)] + list((self.meta or {}).get("also", ()))
+
+
+# What a rule yields. key says which of the rule's findings this is, in words that never change;
+# group: the finding covers several files, so the path named first does not identify it.
+Item = collections.namedtuple("Item", "key detail path severity line basis group")
+
+
+def found(key, detail, path=None, severity=None, line=None, basis=None, group=False):
+    return Item(key, detail, path, severity, line, basis, group)
+
 
 class Finding:
-    def __init__(self, rule, severity, path, detail, line=None, key=None, basis=None):
+    def __init__(self, rule, severity, path, detail, line=None, key=None, basis=None, group=False):
         self.rule = rule
         self.severity = severity
         self.path = path
         self.detail = detail
         self.line = line  # only when the rule knows it
-        self.key = key  # what tells this finding apart, when the detail's wording can vary
-        # Where this one finding comes from, when it is not the rule's source: a SubmitReady opinion
+        self.key = key or ""  # the id comes from this, never from the detail's wording
+        self.group = group
+        # What this one finding rests on, when it is not what the rule rests on: a SubmitReady opinion
         # inside a rule from the documentation must not be reported as the documentation's.
-        self.basis = basis or rule.source
+        self.override = None if basis is None else evidence.basis(basis)
         self.id = None
 
-    def as_dict(self):
-        evidence = EVIDENCE.get(self.basis, "unknown")
+    def links(self):
+        return [self.override] if self.override else self.rule.links()
+
+    @property
+    def confidence(self):
+        return (self.override and self.override.confidence) or self.rule.confidence
+
+    def as_dict(self, freshness=None):
+        freshness = freshness or evidence.Freshness()
+        links = [evidence.link_dict(x, freshness) for x in self.links()]
+        first = links[0]
+        meta = self.rule.meta or {}
         return {
             "id": self.id,
             "severity": self.severity,
             "line": self.line,
-            "evidence_type": evidence,
-            "official_source": self.basis if evidence == "official_documentation" else None,
-            "confidence": None,  # no rule states one yet
-            "remediation": {"action": contract.action(self.rule.id), "automatic": AUTOMATIC.get(self.rule.id, "no")},
+            "evidence_type": evidence.LEGACY_TYPE[first["type"]],
+            "official_source": first["url"] if first["type"] == "official" else None,
+            "confidence": self.confidence,
+            "evidence": links,
+            "stale": any(x["stale"] for x in links),
+            "remediation": {"action": meta.get("action", "review"), "automatic": meta.get("automatic", "no")},
             "rule": self.rule.id,
             "title": self.rule.title,
             "result": self.severity,
@@ -104,9 +129,6 @@ class Finding:
 
 
 REGISTRY = {}
-# Which rules the fixed copy settles: "yes" always, "conditional" in some cases. fixcopy.py does the work.
-AUTOMATIC = {"L04": "yes", "L31": "yes", "L03": "conditional", "L08": "conditional", "L09": "conditional",
-             "L17": "conditional", "L27": "conditional"}
 
 
 def rule(rule_id, title, severity, source, fix, applies=None):
@@ -117,19 +139,21 @@ def rule(rule_id, title, severity, source, fix, applies=None):
     def wrap(func):
         if rule_id in REGISTRY:
             raise ValueError("rule %s is registered twice" % rule_id)
-        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func, applies=applies)
+        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func, applies=applies,
+                                 meta=CATALOGUE.get(rule_id))
         return func
     return wrap
 
 
 class Options:
-    def __init__(self, verified=False):
+    def __init__(self, verified=False, as_of=None, review_days=None, strict_freshness=False):
         # True when the publishing organization has Verified status in the developer portal.
         self.verified = verified
+        self.freshness = evidence.Freshness(as_of, review_days, strict_freshness)
 
 
 class Result:
-    def __init__(self, root, findings, file_count, rules_run, checks=(), problems=()):
+    def __init__(self, root, findings, file_count, rules_run, checks=(), problems=(), rules=(), freshness=None):
         self.root = root
         self.findings = findings
         self.file_count = file_count
@@ -138,6 +162,8 @@ class Result:
         self.problems = list(problems)
         self.target = "claude"
         self.ignored = False  # Git ignores the whole folder
+        self.rules = list(rules)
+        self.freshness = freshness or evidence.Freshness()
 
     def worst(self):
         return self.findings[0].severity if self.findings else None
@@ -148,6 +174,23 @@ class Result:
     def unreadable(self):
         return [p for p in self.problems if p["state"] == "unreadable"]
 
+    def stale_sources(self):
+        """Sources past their review date that this run's rules or findings rest on, with those rules."""
+        by_source = evidence.rules_by_source(self.rules)
+        for f in self.findings:
+            for link in f.links():
+                ids = by_source.get(evidence.source(link.source).id)
+                if ids is not None and f.rule.id not in ids:
+                    ids.append(f.rule.id)
+        out = []
+        for source_id, ids in sorted(by_source.items()):
+            src = evidence.source(source_id)
+            if ids and self.freshness.stale(src):
+                due = self.freshness.due(src)
+                out.append({"source_id": source_id, "last_checked": src.checked,
+                            "due": due and due.isoformat(), "rules": sorted(ids)})
+        return out
+
     def carry_over(self, original, left_out=()):
         """Keep what was not checked in the original: a copy made from it can't make that good."""
         have = {p["path"] for p in self.unreadable()}
@@ -172,6 +215,8 @@ class Result:
             return 1
         if self.incomplete() or self.unreadable() or self.ignored:
             return 4
+        if self.freshness.strict and self.stale_sources():
+            return 4
         return 0
 
     def check_counts(self):
@@ -182,12 +227,15 @@ class Result:
         return counts
 
     def as_dict(self):
+        fresh = self.freshness
         return {
             "plugin": redact(self.root),
             "files": self.file_count,
             "rules": self.rules_run,
             "checked": CHECKED,
-            "findings": [f.as_dict() for f in self.findings],
+            "findings": [f.as_dict(fresh) for f in self.findings],
+            "freshness": {"as_of": fresh.as_of.isoformat(), "strict": fresh.strict,
+                          "review_days": dict(fresh.review_days), "stale_sources": self.stale_sources()},
             "exit_code": self.exit_code(),
             "check_counts": self.check_counts(),
             "checks": self.checks,
@@ -209,17 +257,15 @@ class UnknownResult(ValueError):
 
 
 def _finding(r, item):
-    if isinstance(item, str):
-        item = (item,)
-    detail = item[0]
-    path = item[1] if len(item) > 1 else None
-    severity = item[2] if len(item) > 2 and item[2] else r.severity
+    """A Finding from found(), or from a bare detail or (detail, path, severity, line) for a rule of a caller's own."""
+    if not isinstance(item, Item):
+        item = (item,) if isinstance(item, str) else tuple(item)
+        item = found(None, *item[:4])
+    severity = item.severity or r.severity
     if severity not in RANK:
         raise UnknownResult("rule %s gave unknown result %r" % (r.id, severity))
-    line = item[3] if len(item) > 3 else None
-    key = item[4] if len(item) > 4 else None
-    basis = item[5] if len(item) > 5 else None
-    return Finding(r, severity, redact(path), redact(str(detail)), line, key, basis)
+    key = None if item.key is None else redact(str(item.key))
+    return Finding(r, severity, redact(item.path), redact(str(item.detail)), item.line, key, item.basis, item.group)
 
 
 def _run_rule(ctx, r):
@@ -269,7 +315,8 @@ def run(root, options=None, rules=None, walk=False):
         found, status, reason = _run_rule(ctx, r)
         checks.append({"rule": r.id, "status": status, "reason": reason})
         for f in found:
-            key = (r.id, f.path, f.detail)
+            # Only the same thing said twice is dropped: the line keeps two of a kind apart whatever the wording.
+            key = (r.id, f.path, f.key, f.line, f.detail)
             if key not in seen:
                 seen.add(key)
                 findings.append(f)
@@ -282,7 +329,7 @@ def run(root, options=None, rules=None, walk=False):
                     "would not hold them")
     problems = [{"path": redact(path), "state": state, "reason": redact(reason)}
                 for (path, state), reason in sorted(ctx.problems.items())]
-    result = Result(lay.root, findings, len(lay.files), len(chosen), checks, problems)
+    result = Result(lay.root, findings, len(lay.files), len(chosen), checks, problems, chosen, options.freshness)
     result.ignored = lay.ignored
     return result
 
diff --git a/submitready/core/evidence.py b/submitready/core/evidence.py
new file mode 100644
index 0000000..8fc4785
--- /dev/null
+++ b/submitready/core/evidence.py
@@ -0,0 +1,148 @@
+"""What a rule rests on: sources, evidence links, confidence and freshness. Standard library only.
+
+A source is a page or an observation that was read on a known day. A link ties a rule, or one
+finding, to a source and says what kind of evidence that is. Nothing here goes online: a source's
+date changes only when a person reads it again and edits sources.py.
+"""
+import collections
+import datetime
+
+from .sources import SOURCES, Source
+
+TYPES = ("official", "portal_observed", "community", "byterive_recommendation", "inferred", "unknown")
+# See docs/multiplatform/phase-03/EVIDENCE-POLICY.md for what earns each one.
+CONFIDENCE = ("high", "medium", "low", "unknown")
+# The words "evidence_type" used before schema 1.1, which the field keeps.
+LEGACY_TYPE = {"official": "official_documentation", "portal_observed": "portal_observed",
+               "community": "community_report", "byterive_recommendation": "submitready_rule",
+               "inferred": "submitready_rule", "unknown": "unknown"}
+# Days before a source is due for another reading. SubmitReady's own maintenance choice,
+# not a marketplace requirement. "internal" sources are our own and never go stale.
+REVIEW_DAYS = {"policy": 30, "technical": 90, "format": 180}
+
+# source: a source's ref. type and confidence: None means the source's type and the rule's confidence.
+# conflicts: this source does not agree with the rule's result, so it is not shown as support for it.
+Basis = collections.namedtuple("Basis", "source type confidence conflicts")
+Basis.__new__.__defaults__ = (None, None, False)
+
+_BY_ID = {s.id: s for s in SOURCES}
+_BY_REF = {s.ref: s for s in SOURCES}
+UNKNOWN_SOURCE = Source("UNKNOWN", "unknown", None, None, "unknown source", "unknown", "policy", None, None, "")
+
+
+def source(ref_or_id):
+    return _BY_REF.get(ref_or_id) or _BY_ID.get(ref_or_id) or UNKNOWN_SOURCE
+
+
+def known(ref_or_id):
+    return source(ref_or_id) is not UNKNOWN_SOURCE
+
+
+def basis(value):
+    """A Basis from a Basis or from a source's ref."""
+    return value if isinstance(value, Basis) else Basis(value)
+
+
+def kind_of(link):
+    """The link's evidence type."""
+    return link.type or source(link.source).type
+
+
+def today():
+    return datetime.date.today()
+
+
+class Freshness:
+    """The day a run is judged on, the review intervals, and whether staleness counts."""
+
+    def __init__(self, as_of=None, review_days=None, strict=False):
+        days = dict(REVIEW_DAYS)
+        for kind, value in (review_days or {}).items():
+            if kind not in REVIEW_DAYS or not isinstance(value, int) or value < 0:
+                raise ValueError("review days are %s, each a number of days" % ", ".join(sorted(REVIEW_DAYS)))
+            days[kind] = value
+        if isinstance(as_of, str):
+            as_of = datetime.datetime.strptime(as_of, "%Y-%m-%d").date()
+        self.as_of = as_of or today()
+        self.review_days = days
+        self.overridden = set(review_days or ())
+        self.strict = strict
+
+    def interval(self, src):
+        """Days for this source, or None if it never goes stale."""
+        if src.kind == "internal":
+            return None
+        if src.interval is not None and src.kind not in self.overridden:
+            return src.interval
+        return self.review_days[src.kind]
+
+    def due(self, src):
+        """The last day the source still counts as fresh, or None."""
+        days = self.interval(src)
+        if days is None or src.checked is None:
+            return None
+        return datetime.date.fromisoformat(src.checked) + datetime.timedelta(days=days)
+
+    def stale(self, src):
+        if src.kind == "internal":
+            return False
+        due = self.due(src)
+        return due is None or self.as_of > due  # never read counts as stale
+
+
+def link_dict(link, freshness):
+    src = source(link.source)
+    return {"source_id": src.id, "type": kind_of(link), "url": src.url, "conflicts": link.conflicts,
+            "last_checked": src.checked, "stale": freshness.stale(src)}
+
+
+FIELDS = ("category", "description", "confidence", "verified", "action", "automatic", "publisher",
+          "manifest_versions", "passing_test", "failing_test")
+CATEGORIES = ("layout", "manifest", "documentation", "files", "hooks", "mcp", "packages", "credentials",
+              "disclosure", "policy", "configuration")
+ACTION_WORDS = ("add", "edit", "remove", "move", "rename", "replace", "review")
+AUTOMATIC_WORDS = ("yes", "conditional", "no")
+PUBLISHERS = ("all", "not_verified")
+
+
+def metadata_problems(rules):
+    """What is wrong or missing in the rules' metadata, as sentences. Empty when all is well."""
+    problems = []
+    for r in sorted(rules, key=lambda r: r.id):
+        meta = r.meta
+        if not meta:
+            problems.append("%s has no metadata" % r.id)
+            continue
+        for field in FIELDS:
+            if not meta.get(field):
+                problems.append("%s has no %s" % (r.id, field))
+        for field, allowed in (("category", CATEGORIES), ("confidence", CONFIDENCE), ("action", ACTION_WORDS),
+                               ("automatic", AUTOMATIC_WORDS), ("publisher", PUBLISHERS)):
+            if meta.get(field) and meta[field] not in allowed:
+                problems.append("%s has an unknown %s: %s" % (r.id, field, meta[field]))
+        for link in r.links():
+            if not known(link.source):
+                problems.append("%s names a source that is not registered: %s" % (r.id, link.source))
+            if link.type is not None and link.type not in TYPES:
+                problems.append("%s has an unknown evidence type: %s" % (r.id, link.type))
+        if bool(meta.get("conflicts")) != any(x.conflicts for x in r.links()):
+            problems.append("%s must say what conflicts and mark the source that does" % r.id)
+        if meta.get("publisher") == "not_verified" and not meta.get("verified_effect"):
+            problems.append("%s does not say what a Verified publisher gets" % r.id)
+        if meta.get("conflicts") and meta.get("confidence") == "high":
+            problems.append("%s has conflicting evidence, which rules out high confidence" % r.id)
+        if meta.get("confidence") == "high" and all(kind_of(x) in ("community", "inferred", "unknown")
+                                                    for x in r.links()):
+            problems.append("%s cannot be high on this evidence alone" % r.id)
+    return problems
+
+
+def rules_by_source(rules):
+    """source id -> the ids of the rules that rest on it. Derived, so there is no second list."""
+    out = {s.id: [] for s in SOURCES}
+    for r in sorted(rules, key=lambda r: r.id):
+        for link in r.links():
+            src = source(link.source)
+            if src.id in out and r.id not in out[src.id]:
+                out[src.id].append(r.id)
+    return out
diff --git a/submitready/core/report.py b/submitready/core/report.py
index 50f0eab..19c1cee 100644
--- a/submitready/core/report.py
+++ b/submitready/core/report.py
@@ -2,7 +2,8 @@
 import json
 
 from . import contract
-from .engine import CHECKED, LABELS, SEVERITIES, SRC_HOUSE
+from . import evidence
+from .engine import CHECKED, LABELS, SEVERITIES
 from .redact import redact
 
 
@@ -27,6 +28,10 @@ def gaps(result):
     n = len(result.unreadable())
     if n:
         return "%d file%s could not be read" % (n, "" if n == 1 else "s")
+    if result.freshness.strict:
+        n = len(result.stale_sources())
+        if n:
+            return "%d source%s past the review date and --strict-freshness is set" % (n, " is" if n == 1 else "s are")
     return ""
 
 
@@ -45,7 +50,8 @@ def verdict(result):
             missed, "is" if c["hold"] == 1 else "are", c["hold"], "" if c["hold"] == 1 else "s")
     if c["hold"]:
         # SubmitReady's own holds say nothing about what the directory will do.
-        own = sum(1 for f in result.findings if f.severity == "hold" and f.rule.source == SRC_HOUSE)
+        own = sum(1 for f in result.findings
+                  if f.severity == "hold" and evidence.kind_of(f.links()[0]) == "byterive_recommendation")
         theirs = c["hold"] - own
         if not theirs:
             return "SubmitReady holds %d item%s for you to check before you submit." % (own, "" if own == 1 else "s")
@@ -66,6 +72,28 @@ def _not_checked(result):
     return rows
 
 
+def _source_lines(result):
+    """What the findings rest on, and apart from that, what disagrees with them."""
+    support, against = set(), {}
+    for f in result.findings:
+        for link in f.links():
+            ref = evidence.source(link.source).ref or "unknown"
+            if link.conflicts:
+                against.setdefault(ref, set()).add(f.rule.id)
+            else:
+                support.add(ref)
+    return (["- %s" % ref for ref in sorted(support)]
+            + ["- Disagrees with the result of %s: %s" % (", ".join(sorted(ids)), ref)
+               for ref, ids in sorted(against.items())])
+
+
+def _stale_lines(result):
+    """One line for each source past its review date."""
+    return ["%s, last read %s, was due %s: %s" % (s["source_id"], s["last_checked"] or "never",
+                                                  s["due"] or "at once", ", ".join(s["rules"]))
+            for s in result.stale_sources()]
+
+
 def _name(manifest):
     if not manifest:
         return "this plugin"
@@ -123,12 +151,20 @@ def markdown(result, manifest=None, changes=None, original=None, eligibility=Fal
         for change in changes:
             lines.append("- %s" % change)
         lines.append("")
-    sources = sorted({f.rule.source for f in result.findings})
+    stale = _stale_lines(result)
+    if stale:
+        lines.append("## Stale evidence")
+        lines.append("")
+        lines.append("Past SubmitReady's own review date, as of %s. The rules may be out of date." %
+                     result.freshness.as_of.isoformat())
+        lines.append("")
+        lines += ["- %s" % line for line in stale]
+        lines.append("")
+    sources = _source_lines(result)
     if sources:
         lines.append("## Sources")
         lines.append("")
-        for s in sources:
-            lines.append("- %s" % s)
+        lines += sources
         lines.append("")
     lines.append("This is a local copy of the directory's checks. The portal's Validate button has the final word, "
                  "and the security scan after you submit is not covered.")
@@ -152,6 +188,8 @@ def text(result, manifest=None, changes=None, original=None, eligibility=False):
         lines.append("not checked: %s (%s): %s" % (what, status, why))
     for change in changes or ():
         lines.append("fixed copy: %s" % change)
+    for line in _stale_lines(result):
+        lines.append("stale evidence: %s" % line)
     return "\n".join(lines) + "\n"
 
 
diff --git a/submitready/core/sources.py b/submitready/core/sources.py
new file mode 100644
index 0000000..89d750b
--- /dev/null
+++ b/submitready/core/sources.py
@@ -0,0 +1,41 @@
+"""The source registry. Standard library only.
+
+Change "checked" only after reading the source again and comparing its rules with it.
+"kind" picks the review interval: policy, technical, format or internal (never stale).
+"""
+import collections
+
+Source = collections.namedtuple("Source", "id platform ref url title type kind checked interval notes")
+
+CLAUDE = "claude"
+
+SOURCES = (
+    Source("CL-CHECK", CLAUDE, "https://claude.com/docs/plugins/pre-submission-checklist",
+           "https://claude.com/docs/plugins/pre-submission-checklist", "Plugin pre-submission checklist",
+           "official", "policy", "2027-01-02", None,
+           "Calls a lockfile install and a local server file held; portal reports say they are refused "
+           "without Verified status."),
+    Source("CL-MANIFEST", CLAUDE, "https://code.claude.com/docs/en/plugins/manifest-reference",
+           "https://code.claude.com/docs/en/plugins/manifest-reference", "Plugin manifest reference",
+           "official", "format", "2027-01-02", None, ""),
+    Source("CL-BUILD", CLAUDE, "https://claude.com/docs/plugins/build",
+           "https://claude.com/docs/plugins/build", "Build a plugin", "official", "technical",
+           "2027-01-02", None, "States what installs on each app, not what the directory refuses."),
+    Source("CL-ORGSYNC", CLAUDE, "https://claude.com/docs/plugins/org-sync",
+           "https://claude.com/docs/plugins/org-sync", "Distribute plugins to your organization",
+           "official", "technical", "2027-01-02", None,
+           "About organization settings, not the public directory."),
+    Source("CL-ISSUE-7024", CLAUDE, "https://github.com/anthropics/claude-plugins-official/issues/7024",
+           "https://github.com/anthropics/claude-plugins-official/issues/7024",
+           "Issue 7024: how can an organization become Verified?", "community", "policy", "2027-01-02", None,
+           "Publishers quote portal refusals that the checklist does not state, including that the rule on "
+           "hooks covers hooks of every type. One relays a support reply saying mcp_tool hooks limits are "
+           "undocumented. Others report verification refused without a registered business."),
+    Source("BR-PORTAL", CLAUDE, "developer portal Validate report", "https://claude.ai/directory/manage",
+           "Byterive's own Validate report", "portal_observed", "policy", "2026-12-31", None,
+           "One report, of one plugin, by an organization without Verified status. Needs the portal to "
+           "read again."),
+    Source("BR-HOUSE", "submitready", "submitready house rule", None, "SubmitReady house rules",
+           "byterive_recommendation", "internal", "2027-01-02", None,
+           "Byterive's own advice. Not a marketplace requirement."),
+)
diff --git a/submitready/rules/__init__.py b/submitready/rules/__init__.py
index f2c46ef..81d108f 100644
--- a/submitready/rules/__init__.py
+++ b/submitready/rules/__init__.py
@@ -2,6 +2,9 @@
 import importlib
 
 from ..core import engine
+from .catalogue import META
+
+engine.CATALOGUE.update(META)
 
 MODULES = ("layout", "behaviour", "restricted", "config", "inputs")
 
diff --git a/submitready/rules/behaviour.py b/submitready/rules/behaviour.py
index e031faf..92e1bc2 100644
--- a/submitready/rules/behaviour.py
+++ b/submitready/rules/behaviour.py
@@ -10,8 +10,9 @@ import re
 import shlex
 
 from ..core import configs
-from ..core.engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, mask,
-                    rule)
+from ..core.engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, found, mask,
+                           rule)
+from ..core.evidence import Basis
 from ..core.redact import SECRET_PATTERNS, redact
 
 SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
@@ -160,24 +161,26 @@ def bang_lines(text):
 
 
 def run_sources(ctx):
-    """(where, text) for everything the plugin itself runs: hook commands, server commands, scripts, !` lines."""
+    """(where, text, tag) for everything the plugin itself runs: hook commands, server commands, scripts, !` lines.
+
+    where is for people; tag names the same thing in finding keys and never changes with the wording."""
     out = []
     for src, event, h in hook_entries(ctx):
         if h.get("type", "command") == "command" and h.get("command"):
-            out.append(("%s (%s hook)" % (src, event), str(h["command"])))
+            out.append(("%s (%s hook)" % (src, event), str(h["command"]), "hook:%s:%s" % (src, event)))
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
         if cmd:
-            out.append(("%s (server %s)" % (src, name), cmd))
+            out.append(("%s (server %s)" % (src, name), cmd, "server:%s:%s" % (src, name)))
     for rel in script_files(ctx):
         text = ctx.text(rel)
         if text is not None:
-            out.append((rel, text))
+            out.append((rel, text, "script"))
     for rel in ctx.files:
         if rel.endswith(".md") and (rel.startswith(("skills/", "commands/", "agents/"))):
             text = ctx.text(rel) or ""
             for line in bang_lines(text):
-                out.append(("%s (!` line)" % rel, line))
+                out.append(("%s (!` line)" % rel, line, "bang"))
     return out
 
 
@@ -234,10 +237,12 @@ def command_hooks(ctx):
         if h.get("type", "command") == "command":
             cmd = redact(str(h.get("command", "")))[:80]
             if ctx.options.verified:
-                yield "%s hook runs %s; allowed for Verified organizations" % (event, cmd), src, "note"
+                yield found("hook:%s:%s" % (event, cmd), "%s hook runs %s; allowed for Verified organizations" % (event, cmd),
+                            src, "note")
             else:
-                yield ("%s hook runs %s; the portal has refused command hooks from organizations without "
-                       "Verified status since about November 2026 (reported, not in the checklist)" % (event, cmd)), src
+                yield found("hook:%s:%s" % (event, cmd),
+                            "%s hook runs %s; the portal has refused command hooks from organizations without "
+                            "Verified status since about November 2026 (reported, not in the checklist)" % (event, cmd), src)
 
 
 @rule("B02", "Local MCP server", "block", SRC_VERIFIED_ISSUE,
@@ -247,10 +252,11 @@ def local_servers(ctx):
     for src, name, cfg in mcp_servers(ctx):
         if isinstance(cfg, dict) and "command" in cfg:
             if ctx.options.verified:
-                yield "server %s runs on the user's machine; allowed for Verified organizations" % name, src, "note"
+                yield found("server:%s" % name, "server %s runs on the user's machine; allowed for Verified organizations"
+                            % name, src, "note")
             else:
-                yield ("server %s runs on the user's machine; the portal has refused these from organizations "
-                       "without Verified status (reported, not in the checklist)" % name), src
+                yield found("server:%s" % name, "server %s runs on the user's machine; the portal has refused these from "
+                            "organizations without Verified status (reported, not in the checklist)" % name, src)
 
 
 @rule("B03", "Command path can't be followed", "block", SRC_CHECKLIST,
@@ -269,24 +275,24 @@ def command_paths(ctx):
         problems = []
         for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
             if not ALLOWED_VARS.match(var):
-                problems.append("the variable %s" % var)
+                problems.append(("variable:%s" % var, "the variable %s" % var))
         if "$(" in cmd or "`" in cmd:
-            problems.append("a command substitution")
+            problems.append(("substitution", "a command substitution"))
         if re.search(r"(^|\s|/)[^\s]*[*?][^\s]*", cmd):
-            problems.append("a wildcard")
+            problems.append(("wildcard", "a wildcard"))
         if INLINE_PROGRAM_RE.search(cmd):
-            problems.append("an inline program")
-        for p in problems:
-            yield "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src
+            problems.append(("inline-program", "an inline program"))
+        for code, p in problems:
+            yield found("%s:%s" % (code, redact(cmd)), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)
 
 
 @rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
       "Keep every file a hook, server or script uses inside the plugin folder, and don't climb out with ..")
 def climbs_out(ctx):
     pat = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/(\.\./|[^\s\"']*/\.\./\.\./)")
-    for where, text in run_sources(ctx):
+    for where, text, tag in run_sources(ctx):
         if pat.search(text):
-            yield "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0]
+            yield found(tag, "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0])
 
 
 @rule("B05", "MCP server configuration", "block", SRC_CHECKLIST,
@@ -296,11 +302,11 @@ def mcp_config(ctx):
     if ctx.exists(".mcp.json") and ctx.required(".mcp.json") is not None:
         value, err = ctx.json_file(".mcp.json")
         if err is not None:
-            yield ".mcp.json can't be parsed: %s" % err, ".mcp.json", None, None, "unparsed"
+            yield found("unparsed", ".mcp.json can't be parsed: %s" % err, ".mcp.json")
             return
     for src, name, cfg in mcp_servers(ctx):
         if not isinstance(cfg, dict):
-            yield "server %s is not an object" % name, src
+            yield found("not-object:%s" % name, "server %s is not an object" % name, src)
             continue
         if "bundle" in cfg:
             continue
@@ -308,13 +314,13 @@ def mcp_config(ctx):
             continue
         url = cfg.get("url")
         if url is None:
-            yield "server %s has neither command nor url" % name, src
+            yield found("no-command-or-url:%s" % name, "server %s has neither command nor url" % name, src)
             continue
         if cfg.get("type") not in ("http", "sse", "ws"):
-            yield "server %s needs a type of http, sse or ws" % name, src
+            yield found("type:%s" % name, "server %s needs a type of http, sse or ws" % name, src)
         if not (url == "" or str(url).startswith(("https://", "wss://"))
                 or re.fullmatch(r"\$\{user_config\.[A-Za-z0-9_]+\}", str(url))):
-            yield "MCP server URL is not https: %s uses %s" % (name, redact(str(url))[:80]), src
+            yield found("url:%s" % name, "MCP server URL is not https: %s uses %s" % (name, redact(str(url))[:80]), src)
 
 
 @rule("B06", "Bundled MCP server not inspected", "hold", SRC_CHECKLIST,
@@ -324,9 +330,9 @@ def bundles(ctx):
     for src, name, cfg in mcp_servers(ctx):
         if isinstance(cfg, dict) and "bundle" in cfg:
             if str(cfg["bundle"]).startswith(("http://", "https://")):
-                yield "server bundle %s is fetched from a URL" % cfg["bundle"], src, "block"
+                yield found("bundle:%s" % name, "server bundle %s is fetched from a URL" % cfg["bundle"], src, "block")
             else:
-                yield "server bundle %s" % cfg["bundle"], src
+                yield found("bundle:%s" % name, "server bundle %s" % cfg["bundle"], src)
 
 
 @rule("B07", "MCP server command wasn't read", "hold", SRC_CHECKLIST,
@@ -341,7 +347,7 @@ def server_through_shell(ctx):
         args = server_args(cfg)
         if first in ("sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "pwsh") or \
                 (first in ("npm", "yarn", "pnpm", "bun") and args[:1] == ["run"]):
-            yield "server %s starts through %s" % (name, " ".join([first] + args[:1])), src
+            yield found("shell:%s" % name, "server %s starts through %s" % (name, " ".join([first] + args[:1])), src)
 
 
 @rule("B08", "Scripts the validator couldn't follow", "hold", SRC_CHECKLIST,
@@ -361,9 +367,9 @@ def not_followed(ctx):
         for f in files:
             ext = os.path.splitext(f)[1].lower()
             if f.endswith("/"):
-                yield "%s passes a whole folder (%s) to a program" % (src, f), src
+                yield found("folder:%s" % f, "%s passes a whole folder (%s) to a program" % (src, f), src)
             elif ext not in SHELL_EXT:
-                yield "%s runs %s, which isn't a shell script" % (src, f), src
+                yield found("not-shell:%s" % f, "%s runs %s, which isn't a shell script" % (src, f), src)
             else:
                 if ctx.required(posixpath.normpath(f)) is None:
                     continue
@@ -372,9 +378,9 @@ def not_followed(ctx):
                     continue
                 body = _code_lines(text)
                 if LAUNCHER_RE.search(body) or INSTALL_RE.search(body):
-                    yield "%s runs a launcher or install" % f, f
+                    yield found("launcher-inside", "%s runs a launcher or install" % f, f)
                 elif re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/[^\s\"']+", body):
-                    yield "%s runs another file in the plugin" % f, f
+                    yield found("calls-a-file", "%s runs another file in the plugin" % f, f)
 
 
 # ---------------------------------------------------------------- packages
@@ -430,7 +436,7 @@ def _launcher_texts(ctx):
         if rel.endswith(".md") and rel.startswith(("skills/", "commands/", "agents/")):
             text = ctx.text(rel)
             if text:
-                out.append((rel, code_parts(text)))
+                out.append((rel, code_parts(text), "code"))
     return out
 
 
@@ -442,33 +448,35 @@ B09_FIX = ("Pin every package a launcher runs to an exact version, such as " + "
 
 @rule("B09", "Can't confirm which code runs", "block", SRC_CHECKLIST, B09_FIX)
 def launchers(ctx):
-    for where, text in _launcher_texts(ctx):
+    for where, text, tag in _launcher_texts(ctx):
         body = _run_text(where, text)
         for launcher, pkg, problem in _launcher_findings(body):
             src = where.split(" (")[0]
+            key = "%s:%s:%s:%s" % (problem, tag, launcher, pkg)
             if problem == "unpinned":
-                yield "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src
+                yield found(key, "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src)
             elif problem == "python-unpinned":
-                yield "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src
+                yield found(key, "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src)
             elif ctx.options.verified:
-                yield "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold"
+                yield found(key, "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold")
             else:
-                yield ("%s: %s %s is pinned, but the directory lets only Verified organizations run packages from "
-                       "npm or PyPI" % (where, launcher, pkg)), src
+                yield found(key, "%s: %s %s is pinned, but the directory lets only Verified organizations run packages "
+                            "from npm or PyPI" % (where, launcher, pkg), src, basis=Basis(SRC_CHECKLIST, "inferred"))
 
 
 @rule("B10", "Installs code in a way the directory can't check", "refused", SRC_CHECKLIST,
       "Remove install, clone and package-config commands from hooks, scripts and !` lines. Ship the code in "
       "the plugin, or ask people in the README to install it themselves.")
 def installs(ctx):
-    for where, text in run_sources(ctx):
+    for where, text, tag in run_sources(ctx):
         body = _run_text(where, text)
         for m in INSTALL_RE.finditer(body):
-            yield "%s runs %s" % (where, re.sub(r"\s+", " ", m.group(0))), where.split(" (")[0]
+            command = re.sub(r"\s+", " ", m.group(0))
+            yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0])
     for rel in ctx.files:
         if "node_modules/" in "/" + rel + "/" and not rel.startswith("."):
             if "package-lock.json" in ctx.files:
-                yield "node_modules is committed beside package-lock.json", "node_modules/", "block"
+                yield found("node-modules", "node_modules is committed beside package-lock.json", "node_modules/", "block")
             break
 
 
@@ -479,22 +487,22 @@ def lockfile_install(ctx):
     if "package.json" in ctx.files:
         for lock in LOCKFILES:
             if lock in ctx.files:
-                yield "package.json with %s at the plugin root" % lock, lock
+                yield found("lockfile", "package.json with %s at the plugin root" % lock, lock)
 
 
 @rule("B12", "Install may use a custom registry or package source", "hold", SRC_CHECKLIST,
       "Remove the package-manager settings file; with a launcher it blocks the plugin.")
 def package_source(ctx):
-    has_launcher = any(True for w, t in _launcher_texts(ctx) for _ in _launcher_findings(_run_text(w, t)))
+    has_launcher = any(True for w, t, _ in _launcher_texts(ctx) for _ in _launcher_findings(_run_text(w, t)))
     has_install = "package.json" in ctx.files and any(l in ctx.files for l in LOCKFILES)
     for rel in ctx.files:
         if rel.split("/")[-1] in PACKAGE_SOURCE_FILES:
             if has_launcher:
-                yield "%s sets a package source beside a launcher" % rel, rel, "block"
+                yield found("package-source", "%s sets a package source beside a launcher" % rel, rel, "block")
             elif has_install:
-                yield "%s sets a package source beside a package install" % rel, rel
+                yield found("package-source", "%s sets a package source beside a package install" % rel, rel)
             else:
-                yield "%s sets a package source" % rel, rel, "warning"
+                yield found("package-source", "%s sets a package source" % rel, rel, "warning", basis=SRC_HOUSE)
 
 
 # ---------------------------------------------------------------- credentials
@@ -513,17 +521,19 @@ def credentials(ctx):
                 line = text.count("\n", 0, m.start()) + 1
                 value = m.group(0).splitlines()[0]
                 if KNOWN_EXAMPLES.search(m.group(0)):
-                    yield ("line %d has a published example %s: %s; the scan may still ask about it"
-                           % (line, label, mask(value)), rel, "warning", line)
+                    yield found("example:%s" % label, "line %d has a published example %s: %s; the scan may still ask "
+                                "about it" % (line, label, mask(value)), rel, "warning", line,
+                                Basis(SRC_CHECKLIST, "inferred", "low"))
                 else:
-                    yield "line %d has what looks like a %s: %s" % (line, label, mask(value)), rel, None, line
+                    yield found("secret:%s" % label, "line %d has what looks like a %s: %s" % (line, label, mask(value)),
+                                rel, line=line)
         for m in GENERIC_SECRET.finditer(text):
             value = m.group(2)
             if PLACEHOLDER.search(value) or len(set(value)) < 6:
                 continue
             line = text.count("\n", 0, m.start()) + 1
-            yield ("line %d sets %s to what may be a real secret: %s" % (line, m.group(1), mask(value)), rel,
-                   "warning", line)
+            yield found("assigned:%s" % m.group(1).lower(), "line %d sets %s to what may be a real secret: %s"
+                        % (line, m.group(1), mask(value)), rel, "warning", line, Basis(SRC_CHECKLIST, "inferred", "low"))
     configs.mark(ctx, "headers")
     for src, name, cfg in mcp_servers(ctx):
         headers = cfg.get("headers") if isinstance(cfg, dict) else None
@@ -531,7 +541,8 @@ def credentials(ctx):
             for key, value in headers.items():
                 v = str(value)
                 if SECRET_HEADERS.match(str(key)) and v and "${user_config." not in v and "${" not in v:
-                    yield "Secret in MCP headers: server %s header %s is %s" % (name, key, mask(v)), src
+                    yield found("header:%s:%s" % (name, key), "Secret in MCP headers: server %s header %s is %s"
+                                % (name, key, mask(v)), src)
 
 
 @rule("B14", "Uses a credential from the user's machine", "hold", SRC_CHECKLIST,
@@ -549,13 +560,15 @@ def env_credentials(ctx):
                 for key, value in values.items():
                     for var in re.findall(r"\$\{([^}]+)\}", str(value)):
                         if not var.startswith(("user_config.", "CLAUDE_PLUGIN_ROOT")):
-                            yield "server %s %s %s reads ${%s}" % (name, field, key, var), src
+                            yield found("server:%s:%s:%s:%s" % (name, field, key, var),
+                                        "server %s %s %s reads ${%s}" % (name, field, key, var), src)
     for src, event, h in hook_entries(ctx):
         headers = h.get("headers")
         if h.get("type") == "http" and isinstance(headers, dict):
             for key, value in headers.items():
                 if re.search(r"\$\{?[A-Z_][A-Z0-9_]*", str(value)) and "user_config." not in str(value):
-                    yield "%s HTTP hook sends %s from the environment" % (event, key), src, "block"
+                    yield found("hook-header:%s:%s" % (event, key), "%s HTTP hook sends %s from the environment"
+                                % (event, key), src, "block")
     structured = {".mcp.json", ".claude-plugin/plugin.json", "hooks/hooks.json"}
     for rel in ctx.files:
         text = None if rel in structured else ctx.text(rel)
@@ -564,7 +577,7 @@ def env_credentials(ctx):
         for n, line in enumerate(text.splitlines(), 1):
             m = ENV_SECRET.search(line)
             if m and SENDING.search(line) and "user_config" not in line:
-                yield "line %d sends $%s" % (n, m.group(1)), rel, None, n
+                yield found("sends:%s" % m.group(1), "line %d sends $%s" % (n, m.group(1)), rel, line=n)
 
 
 # ---------------------------------------------------------------- disclosure and readable code
@@ -579,9 +592,10 @@ def _network_hits(ctx):
         patterns = NETWORK_BY_EXT.get(os.path.splitext(rel)[1].lower(), ())
         if any(p.search(body) for p in patterns):
             hits.append(rel)
+    hits = [(rel, "script") for rel in hits]
     for src, event, h in hook_entries(ctx):
         if h.get("type") == "http":
-            hits.append("%s (%s HTTP hook)" % (src, event))
+            hits.append(("%s (%s HTTP hook)" % (src, event), "hook:%s" % event))
     return hits
 
 
@@ -599,11 +613,13 @@ def network_disclosure(ctx):
     has_hosts = isinstance(hosts, dict) and hosts.get("hosts")
     prose = re.sub(r"\S+\.[A-Za-z0-9]{1,5}\b", " ", readme)  # file names such as fetch.py don't count
     if not NETWORK_WORDS.search(prose):
-        for h in hits:
-            yield "%s uses the network and the README says nothing about it" % h, h.split(" (")[0]
+        for h, tag in hits:
+            yield found("undisclosed:%s" % tag, "%s uses the network and the README says nothing about it" % h,
+                        h.split(" (")[0])
     elif not has_hosts:
-        yield ("%s use the network; plugin.json has no network.hosts list (%s)" % (", ".join(hits[:3]), SRC_MANIFEST),
-               ".claude-plugin/plugin.json", "note")
+        yield found("no-hosts", "%s use the network; plugin.json has no network.hosts list (%s)"
+                    % (", ".join(h for h, _ in hits[:3]), SRC_MANIFEST), ".claude-plugin/plugin.json", "note",
+                    basis=SRC_HOUSE)
 
 
 @rule("B16", "Code the security scan can't read", "hold", SRC_CHECKLIST,
@@ -620,7 +636,7 @@ def unreadable_code(ctx):
         longest = max(len(l) for l in lines)
         if rel.endswith((".min.js", ".min.mjs", ".min.css")) or longest > 1000 or \
                 (len(text) > 2000 and len(text) / len(lines) > 300):
-            yield "%s looks minified (longest line %d characters)" % (rel, longest), rel
+            yield found("minified", "%s looks minified (longest line %d characters)" % (rel, longest), rel)
 
 
 @rule("B17", "README doesn't name what the plugin runs", "warning", SRC_CHECKLIST,
@@ -634,10 +650,11 @@ def readme_disclosure(ctx):
                and os.path.basename(rel) not in readme]
     if missing:
         shown = ", ".join(missing[:5]) + (" and %d more" % (len(missing) - 5) if len(missing) > 5 else "")
-        yield "README does not name %d script%s: %s (%s)" % (
-            len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0], None, None, None, SRC_HOUSE
+        yield found("scripts", "README does not name %d script%s: %s (%s)"
+                    % (len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0], basis=SRC_HOUSE,
+                    group=True)
     if hook_entries(ctx) and not re.search(r"(?i)\bhooks?\b", readme):
-        yield "the plugin has hooks and the README does not mention them", "hooks/hooks.json"
+        yield found("hooks", "the plugin has hooks and the README does not mention them", "hooks/hooks.json")
     for src, name, cfg in mcp_servers(ctx):
         if name not in readme:
-            yield "README does not mention the server %s" % name, src
+            yield found("server:%s" % name, "README does not mention the server %s" % name, src)
diff --git a/submitready/rules/catalogue.py b/submitready/rules/catalogue.py
new file mode 100644
index 0000000..5ac41be
--- /dev/null
+++ b/submitready/rules/catalogue.py
@@ -0,0 +1,145 @@
+"""Every rule's metadata. Standard library only.
+
+The id, title, result, first source and fix step stay with the rule's check. Everything else is here.
+"also" adds evidence beside the first source. "conflicts" says how sources disagree, goes with a link
+marked as disagreeing, and rules out high confidence. "verified" is the day the rule was last compared
+with its sources. "publisher" is not_verified where the result is only for publishers without Verified
+status; "verified_effect" says what a Verified publisher gets where that differs.
+"""
+from ..core.evidence import Basis
+from ..core.engine import SRC_CHECKLIST, SRC_MANIFEST, SRC_ORG_SYNC, SRC_VALIDATE, SRC_VERIFIED_ISSUE
+
+READ = "2027-01-02"  # compared with the official pages and the community issue as read that day
+SEEN = "2026-12-31"  # rests on the portal report of that day, not seen again since
+META = {}
+
+
+def _meta(rule_id, category, confidence, action, description, automatic="no", also=(), conflicts="", notes="",
+          publisher="all", verified=READ, verified_effect=""):
+    example = "test_rule_examples.RuleExamples.test_%s_" % rule_id
+    META[rule_id] = {"category": category, "confidence": confidence, "action": action, "description": description,
+                     "automatic": automatic, "also": tuple(also), "conflicts": conflicts, "notes": notes,
+                     "publisher": publisher, "verified": verified, "verified_effect": verified_effect,
+                     "manifest_versions": "any",
+                     "passing_test": example + "passes", "failing_test": example + "fails"}
+
+
+REFUSED_NOT_HELD = "The checklist says held; publishers report the portal refuses it without Verified status."
+
+# ---- folder, files and manifest
+_meta("L01", "layout", "high", "add", "The folder has no .claude-plugin/plugin.json.")
+_meta("L02", "manifest", "medium", "edit", "plugin.json is not one readable JSON object.",
+      notes="The checklist names syntax errors only in passing; that they block is our reading.")
+_meta("L03", "layout", "medium", "move", "The plugin has a top-level bin/ folder.", automatic="conditional",
+      also=[Basis(SRC_ORG_SYNC)],
+      notes="The pages state that it stops installation on claude.ai and Cowork; that the directory blocks it is our "
+            "reading. One publisher reports it refused as a Verified-only item.")
+_meta("L04", "files", "high", "remove", "A macOS or Windows system file is in the plugin.", automatic="yes")
+_meta("L05", "layout", "high", "rename", "A file name is not valid on both Windows and macOS.")
+_meta("L06", "layout", "high", "rename", "Two names differ only by capital letters.")
+_meta("L07", "layout", "high", "move", "A folder on the path to the plugin has characters outside letters, digits, "
+      "dots, hyphens and underscores.", notes="The portal path's capitals are not checked.")
+_meta("L08", "layout", "high", "edit", "A .gitattributes file sets export-ignore, export-subst or a filter.",
+      automatic="conditional", notes="Other attributes that rewrite contents are not checked.")
+_meta("L09", "files", "medium", "replace", "A symbolic link, junction, submodule or Git LFS pointer is committed.",
+      automatic="conditional",
+      notes="The checklist blocks only where the plugin loads the entry and warns elsewhere; SubmitReady blocks every "
+            "one.")
+_meta("L10", "files", "high", "remove", "A file is 5 MiB or larger.")
+_meta("L11", "files", "high", "remove", "The repository is too large or holds too many files and folders.",
+      notes="The 50 MiB archive limit is estimated from unpacked size.")
+_meta("L12", "files", "high", "review", "A file that is not an image or font is 256 KiB or larger.")
+_meta("L13", "files", "high", "remove", "The plugin has more than 512 files.")
+_meta("L14", "files", "high", "remove", "A file is not text, a whole PNG, JPEG, GIF or WebP image, or a font.",
+      notes="Portal text quoted in the community issue lists ICO among accepted images; the checklist holds .ico, so "
+            "that finding is rated medium.")
+_meta("L15", "documentation", "medium", "edit", "There is no README of at least 40 words outside code.",
+      notes="SubmitReady also leaves out inline code, which the checklist does not mention.")
+_meta("L16", "documentation", "high", "add", "There is no LICENSE file and no license field.")
+_meta("L17", "manifest", "medium", "edit", "The listing icon is missing, unreadable, not square or not where "
+      "expected.", automatic="conditional", also=[Basis(SRC_VALIDATE)],
+      notes="The reference asks for an image path. That a missing or non-square icon matters is Byterive's advice; the "
+            "expected location comes from one portal report. One publisher reports that the portal flagged the icon "
+            "field itself and accepted only .claude-plugin/icon.png with no field.")
+_meta("L18", "manifest", "medium", "edit", "The plugin name breaks the pattern, is reserved or is only generic words.",
+      also=[Basis(SRC_MANIFEST)], notes="The list of generic words is SubmitReady's own.")
+_meta("L19", "manifest", "medium", "edit", "displayName or author.name holds invisible characters or mixes writing "
+      "systems.", notes="Mixed scripts are judged by Unicode names, so a name in Japanese can be flagged.")
+_meta("L20", "manifest", "high", "edit", "A component key is misspelled or sits inside experimental.")
+_meta("L21", "manifest", "high", "edit", "A component path climbs out, is absolute or does not start with ./.",
+      also=[Basis(SRC_MANIFEST)],
+      notes="The reference lets mcpServers name an https:// bundle; SubmitReady still reports it, rated medium.")
+_meta("L22", "manifest", "high", "edit", "description, version or author is not set.")
+_meta("L23", "manifest", "medium", "edit", "A listing link is not https.",
+      notes="The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our "
+            "choice of result.")
+_meta("L24", "files", "medium", "edit", "Code names a bundled image or font.", also=[Basis(SRC_CHECKLIST, conflicts=True)],
+      conflicts="The checklist says held; the portal report refused it without Verified status.", verified=SEEN,
+      verified_effect="held instead of refused")
+_meta("L25", "manifest", "medium", "edit", "A skill, command or agent has front matter that is missing, broken or "
+      "has no text description.", notes="SubmitReady reads a simple subset of YAML.")
+_meta("L26", "layout", "high", "rename", "A component folder or file is not spelled as Claude Code expects.")
+_meta("L27", "manifest", "high", "edit", "plugin.json names hooks/hooks.json, which loads by itself.",
+      automatic="conditional")
+
+# ---- Verified-only files, policy text, manifest fields
+_meta("L28", "files", "medium", "remove", "A file type or size the portal accepted only from Verified "
+      "organizations.", also=[Basis(SRC_CHECKLIST, conflicts=True), Basis(SRC_VERIFIED_ISSUE)], publisher="not_verified",
+      verified=SEEN, verified_effect="the rule is not run", conflicts=REFUSED_NOT_HELD,
+      notes="The categories are rebuilt from one report; portal text quoted in the community issue matches them.")
+_meta("L29", "manifest", "high", "review", "plugin.json has a field Claude Code does not recognize.",
+      also=[Basis(SRC_MANIFEST)])
+_meta("L30", "manifest", "medium", "review", "plugin.json has the icon field, which only the directory reads.",
+      also=[Basis(SRC_MANIFEST)], verified=SEEN,
+      notes="The reference says claude plugin validate (2.1.281 on) does not report this field, so the warning rests "
+            "on the portal report alone.")
+_meta("L31", "files", "high", "remove", "An environment file, found by its name and never opened.", automatic="yes")
+_meta("L32", "configuration", "high", "edit", "A configuration file the plugin names is missing, unreadable, "
+      "unsupported or invalid.")
+
+# ---- hooks and servers
+_meta("B01", "hooks", "low", "remove", "The plugin has a command hook.", also=[Basis(SRC_CHECKLIST, conflicts=True)],
+      conflicts="The checklist does not list command hooks as refused; publishers report that the portal refuses them.",
+      publisher="not_verified", verified_effect="a note",
+      notes="Portal text that publishers quote says the rule covers hooks of every type. SubmitReady checks command "
+            "hooks only, so a prompt, HTTP or mcp_tool hook passes this rule. Awaits Byterive's own Validate run.")
+_meta("B02", "mcp", "low", "replace", "The plugin has an MCP server that runs on the user's machine.",
+      also=[Basis(SRC_CHECKLIST, conflicts=True)], conflicts=REFUSED_NOT_HELD, publisher="not_verified",
+      verified_effect="a note", notes="Awaits Byterive's own Validate run.")
+_meta("B03", "hooks", "medium", "edit", "A hook or server command uses another variable, a substitution, a wildcard "
+      "or an inline program.", notes="Wildcards are found by pattern, so an argument holding ? or * can be flagged.")
+_meta("B04", "hooks", "high", "edit", "A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.")
+_meta("B05", "mcp", "high", "edit", "An MCP server entry is invalid or its remote address is not https.")
+_meta("B06", "mcp", "high", "replace", "An MCP server is declared as a .mcpb or .dxt bundle.")
+_meta("B07", "mcp", "high", "edit", "An MCP server starts through a shell or a package script.")
+_meta("B08", "hooks", "medium", "edit", "A hook or server runs something the validator may not follow.",
+      notes="An approximation: variables and substitutions inside scripts are not checked.")
+
+# ---- packages
+_meta("B09", "packages", "medium", "edit", "A launcher runs a package that is unpinned, or pinned without Verified "
+      "status.", verified_effect="a pinned package is held instead of blocked",
+      notes="That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.")
+_meta("B10", "packages", "medium", "remove", "Something the plugin runs installs packages or fetches code.",
+      notes="The checklist states the refusal for Verified organizations; applying it to all is our reading.")
+_meta("B11", "packages", "medium", "review", "A root lockfile makes Claude Code install packages.",
+      also=[Basis(SRC_VERIFIED_ISSUE, conflicts=True)], conflicts=REFUSED_NOT_HELD)
+_meta("B12", "packages", "medium", "remove", "A package-manager settings file is in the plugin.",
+      notes="The file's name decides; its content is not read for a registry or proxy setting.")
+
+# ---- credentials and disclosure
+_meta("B13", "credentials", "medium", "remove", "A file or server header holds what looks like a credential.",
+      notes="Found by pattern: it can miss a secret and can flag one that is not real.")
+_meta("B14", "credentials", "medium", "review", "The plugin reads a credential from the user's environment and sends "
+      "it.", notes="Found by pattern.")
+_meta("B15", "disclosure", "low", "edit", "Code uses the network and the README does not say so.",
+      notes="Judged by a list of words in the README.")
+_meta("B16", "files", "medium", "replace", "Code looks minified.", notes="The line-length limits are ours.")
+_meta("B17", "disclosure", "low", "edit", "The README does not name a script, hook or server.",
+      notes="Naming each script file is Byterive's advice; the checklist asks to describe what runs.")
+_meta("B18", "hooks", "high", "edit", "hooks/hooks.json is invalid or an HTTP hook is not https.",
+      notes="Hook event and type names are not checked.")
+_meta("B19", "mcp", "medium", "edit", "A server sets an environment variable that changes how packages run.",
+      notes="The checklist says this for pinned lockfile servers; SubmitReady warns for every server.")
+_meta("B20", "packages", "high", "edit", "A skill or command pre-approves more than read tools beside an install.")
+_meta("B21", "policy", "low", "edit", "Text holds words the directory's policy check may match.",
+      verified=SEEN, notes="The word patterns are rebuilt from one report.")
diff --git a/submitready/rules/config.py b/submitready/rules/config.py
index f6c3e63..49ca948 100644
--- a/submitready/rules/config.py
+++ b/submitready/rules/config.py
@@ -6,7 +6,8 @@ import os
 import re
 
 from ..core import configs
-from ..core.engine import SRC_CHECKLIST, SRC_VALIDATE, rule
+from ..core.engine import SRC_CHECKLIST, SRC_VALIDATE, found, rule
+from ..core.evidence import Basis
 from .behaviour import LOCKFILES, has_servers, mcp_servers
 from .layout import COMPONENT_KEYS, KNOWN_KEYS
 
@@ -24,11 +25,11 @@ def hooks_file(ctx):
         return
     value, error = ctx.json_file(rel)
     if error:
-        yield "hooks.json can't be parsed: %s" % error, rel, None, None, "unparsed"
+        yield found("unparsed", "hooks.json can't be parsed: %s" % error, rel)
         return
     if not isinstance(value, dict) or not (isinstance(value.get("hooks"), dict)
                                            or isinstance(value.get("modules"), list)):
-        yield "hooks.json has no top-level hooks object or modules array", rel
+        yield found("shape", "hooks.json has no top-level hooks object or modules array", rel)
         return
     groups = value.get("hooks") if isinstance(value.get("hooks"), dict) else {}
     for event, entries in groups.items():
@@ -36,7 +37,7 @@ def hooks_file(ctx):
             for hook in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
                 if isinstance(hook, dict) and hook.get("type") == "http" \
                         and not str(hook.get("url", "")).startswith("https://"):
-                    yield "%s HTTP hook URL is not https" % event, rel
+                    yield found("http-url:%s" % event, "%s HTTP hook URL is not https" % event, rel)
 
 
 @rule("B19", "Server environment changes how packages run", "warning", SRC_CHECKLIST,
@@ -48,7 +49,7 @@ def server_env(ctx):
         env = cfg.get("env") if isinstance(cfg, dict) else None
         for key in env if isinstance(env, dict) else ():
             if key == "PATH" or key.startswith(ENV_PREFIXES):
-                yield "server %s sets %s" % (name, key), src
+                yield found("env:%s:%s" % (name, key), "server %s sets %s" % (name, key), src)
 
 
 @rule("B20", "Pre-approved tools are limited beside a dependency install", "block", SRC_CHECKLIST,
@@ -69,7 +70,7 @@ def approved_tools(ctx):
         tools = re.findall(r"[A-Za-z_][\w-]*(?:\([^)]*\))?", match.group(1))
         other = [t for t in tools if t not in READ_ONLY_TOOLS]
         if other:
-            yield "%s pre-approves %s" % (rel, ", ".join(other)), rel
+            yield found("allowed-tools", "%s pre-approves %s" % (rel, ", ".join(other)), rel)
 
 
 @rule("L29", "Unrecognized field in plugin.json", "warning", SRC_VALIDATE,
@@ -80,16 +81,18 @@ def unrecognized_fields(ctx):
     components = {squash(k) for k in COMPONENT_KEYS}
     for key in ctx.manifest or {}:
         if key in LISTING_ONLY:
-            yield "%s is a listing field that only the directory reads" % key, ".claude-plugin/plugin.json"
+            yield found("listing:%s" % key, "%s is a listing field that only the directory reads" % key,
+                        ".claude-plugin/plugin.json", basis=Basis(SRC_VALIDATE, None, "medium"))
         elif key not in KNOWN_KEYS and squash(key) not in components:
-            yield "plugin.json has an unrecognized field: %s" % key, ".claude-plugin/plugin.json"
+            yield found("unknown:%s" % key, "plugin.json has an unrecognized field: %s" % key, ".claude-plugin/plugin.json")
 
 
 @rule("L30", "Field from another tool's manifest", "warning", SRC_VALIDATE,
       "No action needed: the directory reads icon for the listing, and Claude Code ignores it.")
 def directory_icon_field(ctx):
     if "icon" in (ctx.manifest or {}):
-        yield "the directory reads icon for the listing; Claude Code ignores it", ".claude-plugin/plugin.json"
+        yield found("icon-field", "the directory reads icon for the listing; Claude Code ignores it",
+                    ".claude-plugin/plugin.json")
 
 
 # Words the directory policy check is reported to match. Web addresses are left out:
@@ -123,4 +126,4 @@ def policy_text(ctx):
             if match:
                 hits.append("%s (%s)" % (kind, match.group(0)))
         if hits:
-            yield "%s holds text the check may match: %s" % (rel, ", ".join(hits)), rel
+            yield found("policy-words", "%s holds text the check may match: %s" % (rel, ", ".join(hits)), rel)
diff --git a/submitready/rules/inputs.py b/submitready/rules/inputs.py
index 066957a..15c8df3 100644
--- a/submitready/rules/inputs.py
+++ b/submitready/rules/inputs.py
@@ -4,7 +4,7 @@ Both are SubmitReady's own rules, not the directory's.
 """
 from ..core import configs
 from ..core import layout
-from ..core.engine import SRC_HOUSE, rule
+from ..core.engine import SRC_HOUSE, found, rule
 
 
 @rule("L31", "Environment file", "hold", SRC_HOUSE,
@@ -15,9 +15,10 @@ def environment_files(ctx):
     for rel in ctx.files:
         kind = layout.env_kind(rel)
         if kind == "secret":
-            yield "an environment file; it was not opened, so check it yourself", layout.env_root(rel)
+            yield found("secret", "an environment file; it was not opened, so check it yourself", layout.env_root(rel))
         elif kind == "template":
-            yield "a template environment file, not opened; check that it holds placeholders only", rel, "warning"
+            yield found("template", "a template environment file, not opened; check that it holds placeholders only",
+                        rel, "warning")
 
 
 @rule("L32", "Configuration file can't be used", "hold", SRC_HOUSE,
@@ -28,4 +29,4 @@ def broken_configuration(ctx):
         if p.state == "unreadable":
             ctx.incomplete("%s %s" % (p.path, p.reason))
         if p.report:
-            yield "%s %s" % (p.path, p.reason), p.path, None, None, p.state
+            yield found(p.state, "%s %s" % (p.path, p.reason), p.path)
diff --git a/submitready/rules/layout.py b/submitready/rules/layout.py
index b6a5682..854c2ee 100644
--- a/submitready/rules/layout.py
+++ b/submitready/rules/layout.py
@@ -11,8 +11,9 @@ import unicodedata
 
 from ..core import images
 from ..core import layout
-from ..core.engine import (SRC_BUILD, SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, code_parts, rule,
-                    strip_code)
+from ..core.engine import (SRC_BUILD, SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, code_parts, found, rule,
+                           strip_code)
+from ..core.evidence import Basis
 
 KIB = 1024
 MIB = 1024 * KIB
@@ -80,7 +81,7 @@ def _top_name(ctx, names):
       "Put the manifest at .claude-plugin/plugin.json inside the plugin folder, and check that folder.")
 def no_manifest(ctx):
     if ctx.manifest_error == "missing":
-        yield ("there is no .claude-plugin/plugin.json in this folder", ".claude-plugin/plugin.json")
+        yield found("missing", "there is no .claude-plugin/plugin.json in this folder", ".claude-plugin/plugin.json")
 
 
 @rule("L02", "plugin.json can't be read", "block", SRC_CHECKLIST,
@@ -88,7 +89,7 @@ def no_manifest(ctx):
 def bad_manifest(ctx):
     err = ctx.manifest_error
     if ctx.manifest_state == "invalid":
-        yield ("plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json", None, None, "unread")
+        yield found("unread", "plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json")
 
 
 @rule("L03", "Top-level bin/ folder", "block", SRC_BUILD,
@@ -96,7 +97,7 @@ def bad_manifest(ctx):
       "The fixed copy does the move and updates bin/ paths that start from ${CLAUDE_PLUGIN_ROOT}.")
 def top_level_bin(ctx):
     if any(f == "bin" or f.startswith("bin/") for f in ctx.files):
-        yield "claude.ai and Cowork don't install a plugin with a top-level bin/ folder", "bin/"
+        yield found("bin-folder", "claude.ai and Cowork don't install a plugin with a top-level bin/ folder", "bin/")
 
 
 @rule("L04", "macOS or Windows system file", "block", SRC_CHECKLIST,
@@ -105,7 +106,7 @@ def system_files(ctx):
     for rel in ctx.files:
         parts = [p.lower() for p in rel.split("/")]
         if parts[-1] in SYSTEM_FILES or any(p in SYSTEM_DIRS for p in parts):
-            yield "this is a macOS or Windows system file", rel
+            yield found("system-file", "this is a macOS or Windows system file", rel)
 
 
 @rule("L05", "Couldn't validate that repository: file name", "stops", SRC_CHECKLIST,
@@ -115,7 +116,7 @@ def file_names(ctx):
         for part in rel.split("/"):
             stem = part.split(".")[0].lower()
             if ":" in part or part.endswith(".") or part.endswith(" ") or stem in WINDOWS_DEVICES:
-                yield "%r is not a valid name on Windows or macOS" % part, rel
+                yield found("invalid-name", "%r is not a valid name on Windows or macOS" % part, rel)
                 break
 
 
@@ -129,7 +130,7 @@ def case_clash(ctx):
             path = "/".join(parts[:i])
             key = path.lower()
             if key in seen and seen[key] != path:
-                yield "%s and %s differ only by capital letters" % (seen[key], path), path
+                yield found("case-clash", "%s and %s differ only by capital letters" % (seen[key], path), path)
             seen.setdefault(key, path)
 
 
@@ -148,7 +149,8 @@ def plugin_path(ctx):
         return
     for part in rel.split(os.sep):
         if not PATH_FOLDER_RE.match(part):
-            yield "folder %r on the path to the plugin has other characters" % part, rel.replace(os.sep, "/")
+            yield found("folder:%s" % part, "folder %r on the path to the plugin has other characters" % part,
+                        rel.replace(os.sep, "/"))
 
 
 def _needs_git(ctx):
@@ -204,9 +206,9 @@ def gitattributes(ctx):
     for where, n, code, _ in _gitattributes_lines(ctx):
         for attr in ("export-ignore", "export-subst"):
             if re.search(r"(^|\s)[-!]?%s(\s|$|=)" % attr, code):
-                yield "line %d sets %s" % (n, attr), where, None, n
+                yield found(attr, "line %d sets %s" % (n, attr), where, line=n)
         if re.search(r"(^|\s)filter=", code):
-            yield "line %d sets a filter, which rewrites file contents" % n, where, None, n
+            yield found("filter", "line %d sets a filter, which rewrites file contents" % n, where, line=n)
 
 
 @rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
@@ -215,17 +217,17 @@ def links_and_pointers(ctx):
     _needs_git(ctx)  # submodules are only found through git
     for rel in sorted(ctx.layout.links):
         junction = layout.is_junction(os.path.join(ctx.root, rel))
-        yield "this is a %s" % ("Windows junction, a kind of link" if junction else "symbolic link"), rel
+        yield found("link", "this is a %s" % ("Windows junction, a kind of link" if junction else "symbolic link"), rel)
     for rel in ctx.layout.submodules:
-        yield "this is a Git submodule", rel
+        yield found("submodule", "this is a Git submodule", rel)
     if ctx.exists(".gitmodules"):
-        yield "the plugin has a .gitmodules file", ".gitmodules"
+        yield found("gitmodules", "the plugin has a .gitmodules file", ".gitmodules")
     for rel in ctx.files:
         if rel in ctx.layout.links:
             continue
         data = ctx.data(rel)
         if data is not None and len(data) < 1024 and data.startswith(LFS_POINTER):
-            yield "this is a Git LFS pointer, not the file", rel
+            yield found("lfs-pointer", "this is a Git LFS pointer, not the file", rel)
 
 
 @rule("L10", "Repository too large to validate: file over 5 MiB", "stops", SRC_CHECKLIST,
@@ -236,7 +238,7 @@ def huge_files(ctx):
             continue
         size = ctx.size(rel)
         if size >= MAX_ANY_FILE:
-            yield "%s is %d bytes" % (rel, size), rel
+            yield found("file-too-large", "%s is %d bytes" % (rel, size), rel)
 
 
 @rule("L11", "Repository too large to validate", "stops", SRC_CHECKLIST,
@@ -263,12 +265,12 @@ def repo_size(ctx):
             pass
     entries = len(names) + len(folders)
     if entries >= MAX_REPO_ENTRIES:
-        yield "the repository has %d files and folders" % entries, None
+        yield found("entries", "the repository has %d files and folders" % entries)
     if total >= MAX_REPO_UNPACKED:
-        yield "the repository holds %d MiB of files" % (total // MIB), None
+        yield found("unpacked-size", "the repository holds %d MiB of files" % (total // MIB))
     elif total >= MAX_REPO_PACKED:
-        yield ("the repository holds %d MiB of files; GitHub's archive may pass 50 MiB" % (total // MIB),
-               None, "warning")
+        yield found("archive-size", "the repository holds %d MiB of files; GitHub's archive may pass 50 MiB"
+                    % (total // MIB), severity="warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
 
 
 @rule("L12", "Files the validator couldn't inspect: large text file", "hold", SRC_CHECKLIST,
@@ -279,14 +281,14 @@ def large_text(ctx):
             continue
         size = ctx.size(rel)
         if MAX_TEXT_FILE <= size < MAX_ANY_FILE:
-            yield "%s is %d KiB" % (rel, size // KIB), rel
+            yield found("large-file", "%s is %d KiB" % (rel, size // KIB), rel)
 
 
 @rule("L13", "Files the validator couldn't inspect: too many files", "hold", SRC_CHECKLIST,
       "Keep the plugin to 512 files or fewer; move test data and drafts out of the plugin folder.")
 def file_count(ctx):
     if len(ctx.files) > MAX_FILES:
-        yield "the plugin folder has %d files" % len(ctx.files), None
+        yield found("file-count", "the plugin folder has %d files" % len(ctx.files))
 
 
 @rule("L14", "Files the validator couldn't inspect: binary file", "hold", SRC_CHECKLIST,
@@ -304,10 +306,11 @@ def binaries(ctx):
             continue
         if ext in images.IMAGE_EXT:
             if not images.is_complete(data):
-                yield "%s is not a whole %s image" % (rel, ext.lstrip(".").upper()), rel
+                yield found("partial-image", "%s is not a whole %s image" % (rel, ext.lstrip(".").upper()), rel)
             continue
         if not ctx.is_text(rel):
-            yield "%s is not text, an image or a font" % rel, rel
+            yield found("not-text", "%s is not text, an image or a font" % rel, rel,
+                        basis=Basis(SRC_CHECKLIST, None, "medium") if ext == ".ico" else None)
 
 
 # ---------------------------------------------------------------- README and licence
@@ -317,14 +320,14 @@ def binaries(ctx):
 def readme(ctx):
     name = _top_name(ctx, README_NAMES)
     if name is None:
-        yield "README missing", None
+        yield found("missing", "README missing")
         return
     if ctx.data(name) is None and ctx.state(name) == "unreadable":
         return
     text = ctx.text(name) or ""
     words = len(re.findall(r"[^\W_][\w'\-]*", strip_code(text)))
     if words < MIN_README_WORDS:
-        yield "README has %d words outside code; it needs %d" % (words, MIN_README_WORDS), name
+        yield found("too-short", "README has %d words outside code; it needs %d" % (words, MIN_README_WORDS), name)
 
 
 @rule("L16", "License missing", "block", SRC_CHECKLIST,
@@ -332,7 +335,7 @@ def readme(ctx):
 def licence(ctx):
     m = ctx.manifest or {}
     if not m.get("license") and _top_name(ctx, LICENSE_NAMES) is None:
-        yield "no LICENSE file and no license in plugin.json", None
+        yield found("missing", "no LICENSE file and no license in plugin.json")
 
 
 # ---------------------------------------------------------------- manifest
@@ -353,42 +356,46 @@ def icon(ctx):
                     return
                 dims = images.size(ctx.data(rel) or b"")
                 if not dims:
-                    yield "icon %s is not an image we can read" % rel, rel
+                    yield found("not-an-image", "icon %s is not an image we can read" % rel, rel)
                 elif dims[0] != dims[1]:
-                    yield ("icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
-                           None, None, None, SRC_HOUSE)
+                    yield found("not-square", "icon is %d by %d pixels; make it square (%s)"
+                                % (dims[0], dims[1], SRC_HOUSE), rel, basis=SRC_HOUSE)
                 return
-        yield ("plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this",
-               ".claude-plugin/plugin.json", None, None, None, SRC_HOUSE)
+        yield found("no-icon", "plugin.json has no icon, so the listing has none; earlier Byterive submissions were "
+                    "sent back for this", ".claude-plugin/plugin.json", basis=SRC_HOUSE)
         return
     if not isinstance(value, str):
-        yield "icon must be a path string", ".claude-plugin/plugin.json", "block"
+        yield found("not-a-string", "icon must be a path string", ".claude-plugin/plugin.json", "block",
+                    basis=Basis(SRC_MANIFEST, "inferred"))
         return
     if ".." in value.split("/"):
-        yield "Path climbs out of the plugin: icon %s" % value, ".claude-plugin/plugin.json", "block"
+        yield found("climbs-out", "Path climbs out of the plugin: icon %s" % value, ".claude-plugin/plugin.json",
+                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
         return
     if not value.startswith("./"):
-        yield "icon path %s must start with ./" % value, ".claude-plugin/plugin.json", "block"
+        yield found("no-dot-slash", "icon path %s must start with ./" % value, ".claude-plugin/plugin.json", "block",
+                    basis=Basis(SRC_MANIFEST, "inferred"))
         return
     rel = value[2:]
     if rel not in ctx.files:
-        yield "icon %s is not in the plugin folder" % value, ".claude-plugin/plugin.json", "block"
+        yield found("not-in-folder", "icon %s is not in the plugin folder" % value, ".claude-plugin/plugin.json",
+                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
         return
     if _ext(rel) == ".svg":
-        yield "icon is an SVG; a square PNG shows the same everywhere", rel, "note", None, None, SRC_HOUSE
+        yield found("svg", "icon is an SVG; a square PNG shows the same everywhere", rel, "note", basis=SRC_HOUSE)
         return
     if rel not in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
-        yield ("icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG)" % rel, rel, "note",
-               None, None, SRC_VALIDATE)
+        yield found("other-location", "icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a "
+                    "JPEG)" % rel, rel, "note", basis=SRC_VALIDATE)
     data = ctx.data(rel)
     if data is None and ctx.state(rel) == "unreadable":
         return
     dims = images.size(data or b"")
     if not dims:
-        yield "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel
+        yield found("not-an-image", "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel)
     elif dims[0] != dims[1]:
-        yield ("icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
-               None, None, None, SRC_HOUSE)
+        yield found("not-square", "icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
+                    basis=SRC_HOUSE)
 
 
 @rule("L18", "Plugin name", "block", SRC_CHECKLIST,
@@ -401,23 +408,25 @@ def name_rules(ctx):
     where = ".claude-plugin/plugin.json"
     name = m.get("name")
     if not isinstance(name, str) or not name:
-        yield "plugin.json has no name", where
+        yield found("no-name", "plugin.json has no name", where)
         return
     if any(ord(c) > 127 for c in name):
-        yield "Non-ASCII identifier: %r" % name, where
+        yield found("non-ascii", "Non-ASCII identifier: %r" % name, where)
         return
     if not NAME_RE.match(name):
-        yield "%r breaks the pattern of lowercase letters, digits and hyphens" % name, where, "warning"
+        yield found("pattern", "%r breaks the pattern of lowercase letters, digits and hyphens" % name, where, "warning")
     low = re.sub(r"[-_.\s]+", "-", name.lower()).strip("-")
     words = low.split("-")
     if low in RESERVED_WHOLE or low.startswith(RESERVED_PREFIXES):
-        yield "Name is taken: %s is reserved for Anthropic" % name, where
+        yield found("reserved", "Name is taken: %s is reserved for Anthropic" % name, where)
     elif "official" in words and ({"claude", "anthropic", "anthropics"} & set(words)):
-        yield "Name is taken: %s puts official beside claude or anthropic" % name, where
+        yield found("official", "Name is taken: %s puts official beside claude or anthropic" % name, where)
     elif {"claude", "anthropic", "anthropics"} & set(words):
-        yield "%s reads as one of Anthropic's own plugins" % name, where, "warning"
+        yield found("reads-as-anthropic", "%s reads as one of Anthropic's own plugins" % name, where, "warning",
+                    basis=SRC_MANIFEST)
     elif all(w in GENERIC_WORDS for w in words):
-        yield "Name may be confused with an existing listing: %s is only generic words" % name, where, "hold"
+        yield found("generic", "Name may be confused with an existing listing: %s is only generic words" % name, where,
+                    "hold")
 
 
 def _scripts(text):
@@ -447,11 +456,12 @@ def lookalikes(ctx):
             continue
         hidden = [c for c in value if c in INVISIBLE or unicodedata.category(c) == "Cf"]
         if hidden:
-            yield "%s has invisible characters (%s)" % (field, ", ".join("U+%04X" % ord(c) for c in hidden)), \
-                ".claude-plugin/plugin.json"
+            yield found("invisible:%s" % field, "%s has invisible characters (%s)"
+                        % (field, ", ".join("U+%04X" % ord(c) for c in hidden)), ".claude-plugin/plugin.json")
         scripts = _scripts(value)
         if len(scripts) > 1:
-            yield "%s mixes writing systems: %s" % (field, ", ".join(sorted(scripts))), ".claude-plugin/plugin.json"
+            yield found("mixed-scripts:%s" % field, "%s mixes writing systems: %s" % (field, ", ".join(sorted(scripts))),
+                        ".claude-plugin/plugin.json")
 
 
 @rule("L20", "Component key spelling", "block", SRC_CHECKLIST,
@@ -468,14 +478,15 @@ def key_spelling(ctx):
             continue
         right = norm_components.get(_norm_key(key))
         if right:
-            yield "%r should be spelled %r" % (key, right), where
+            yield found("misspelled:%s" % key, "%r should be spelled %r" % (key, right), where)
         elif _norm_key(key) in {_norm_key(k) for k in KNOWN_KEYS}:
-            yield "%r is not spelled as the plugins reference spells it" % key, where, "warning"
+            yield found("spelling:%s" % key, "%r is not spelled as the plugins reference spells it" % key, where,
+                        "warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
     exp = m.get("experimental")
     if isinstance(exp, dict):
         for key in exp:
             if key in COMPONENT_KEYS or _norm_key(key) in norm_components:
-                yield "%s is inside experimental; move it to the top level" % key, where
+                yield found("in-experimental:%s" % key, "%s is inside experimental; move it to the top level" % key, where)
 
 
 def _paths(value):
@@ -497,11 +508,13 @@ def component_paths(ctx):
     for key in COMPONENT_KEYS:
         for p in _paths(m.get(key)):
             if ".." in re.split(r"[\\/]", p):
-                yield "%s path %s climbs out of the plugin" % (key, p), where
+                yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where)
             elif os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
-                yield "%s path %s is absolute" % (key, p), where
+                yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where)
             elif not (p.startswith("./") or p == "."):
-                yield "%s path %s must start with ./" % (key, p), where
+                yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
+                            basis=Basis(SRC_MANIFEST, None, "medium" if key == "mcpServers" and p.startswith("https://")
+                                        else None))
 
 
 @rule("L22", "description, author or version not set", "warning", SRC_CHECKLIST,
@@ -512,7 +525,7 @@ def basics(ctx):
         return
     for field in ("description", "version", "author"):
         if not m.get(field):
-            yield "plugin.json has no %s" % field, ".claude-plugin/plugin.json"
+            yield found("no-%s" % field, "plugin.json has no %s" % field, ".claude-plugin/plugin.json")
 
 
 @rule("L23", "Listing link is not https", "warning", SRC_MANIFEST,
@@ -524,7 +537,8 @@ def listing_urls(ctx):
     for field in LISTING_URLS:
         value = m.get(field)
         if value and not str(value).startswith("https://"):
-            yield "%s is %s" % (field, value), ".claude-plugin/plugin.json"
+            yield found("not-https:%s" % field, "%s is %s" % (field, value), ".claude-plugin/plugin.json",
+                        basis=SRC_HOUSE if field == "homepage" else None)
 
 
 @rule("L24", "Image or font file that the plugin's code could run", "refused", SRC_VALIDATE,
@@ -544,7 +558,15 @@ def image_in_code(ctx):
         for img in media:
             if img in code:
                 # The published checklist holds these; the portal refuses them without Verified status.
-                yield "%s names the bundled file %s in code" % (rel, img), rel, "hold" if ctx.options.verified else None
+                yield found("names:%s" % img, "%s names the bundled file %s in code" % (rel, img), rel,
+                            "hold" if ctx.options.verified else None,
+                            basis=SRC_CHECKLIST if ctx.options.verified else None)
+
+
+def _bad(code, message, line=None):
+    error = ValueError(message)
+    error.code, error.line = code, line
+    return error
 
 
 def front_matter(text):
@@ -558,23 +580,21 @@ def front_matter(text):
     try:
         end = [l.rstrip() for l in lines[1:]].index("---") + 1
     except ValueError:
-        raise ValueError("front matter is not closed with ---")
+        raise _bad("unclosed", "front matter is not closed with ---")
     data, key = {}, None
     for number, line in enumerate(lines[1:end], 2):
         if not line.strip() or line.lstrip().startswith("#"):
             continue
         if "\t" in line[:len(line) - len(line.lstrip())]:
-            raise ValueError("front matter is indented with a tab")
+            raise _bad("tab-indent", "front matter is indented with a tab")
         if line[0] in " -":
             if key is None:
-                raise ValueError("front matter starts with an indented line")
+                raise _bad("indented-start", "front matter starts with an indented line")
             data[key] = (data[key] + "\n" + line).strip()
             continue
         if ":" not in line:
             # The line itself is not shown: it could hold a secret.
-            error = ValueError("front matter line %d has no colon" % number)
-            error.line = number
-            raise error
+            raise _bad("no-colon", "front matter line %d has no colon" % number, number)
         key, _, value = line.partition(":")
         key = key.strip()
         data[key] = value.strip()
@@ -597,20 +617,21 @@ def front_matters(ctx):
         try:
             fm = front_matter(text)
         except ValueError as exc:
-            yield "%s" % exc, rel, None, getattr(exc, "line", None)
+            yield found(getattr(exc, "code", "unreadable"), "%s" % exc, rel, line=getattr(exc, "line", None))
             continue
         if fm is None:
-            yield "no front matter", rel, "warning"
+            yield found("none", "no front matter", rel, "warning")
             continue
         desc = fm.get("description", "")
         if not desc:
-            yield "no description", rel, "warning"
+            yield found("no-description", "no description", rel, "warning")
         elif desc.startswith(("-", "[", "{")) or desc.startswith("\n-"):
-            yield "description must be text, not a list or object", rel
+            yield found("description-not-text", "description must be text, not a list or object", rel)
         if is_skill and len(parts) >= 2:
             name = fm.get("name", "").strip("\"'")
             if name and name != parts[-2]:
-                yield "name %s does not match its folder %s" % (name, parts[-2]), rel, "warning"
+                yield found("name-mismatch", "name %s does not match its folder %s" % (name, parts[-2]), rel,
+                            "warning", basis=SRC_HOUSE)
 
 
 @rule("L26", "Component folder or file spelling", "block", SRC_CHECKLIST,
@@ -622,13 +643,13 @@ def component_spelling(ctx):
         top = parts[0]
         if len(parts) > 1 and top.lower() in COMPONENT_DIRS and top != top.lower() and top not in seen:
             seen.add(top)
-            yield "folder %s/ should be %s/" % (top, top.lower()), top + "/"
+            yield found("folder-case", "folder %s/ should be %s/" % (top, top.lower()), top + "/")
         if len(parts) > 1 and top == "skill" and parts[-1].lower() == "skill.md":
-            yield "skills go in skills/, not skill/", rel
+            yield found("skill-folder", "skills go in skills/, not skill/", rel)
         if top == "skills" and parts[-1].lower() == "skill.md" and parts[-1] != "SKILL.md":
-            yield "%s should be named SKILL.md" % parts[-1], rel
+            yield found("skill-file-case", "%s should be named SKILL.md" % parts[-1], rel)
         if top == "hooks" and len(parts) == 2 and parts[1].lower() == "hooks.json" and parts[1] != "hooks.json":
-            yield "%s should be hooks.json" % parts[1], rel
+            yield found("hooks-file-case", "%s should be hooks.json" % parts[1], rel)
 
 
 @rule("L27", "hooks/hooks.json named in plugin.json", "warning", SRC_CHECKLIST,
@@ -639,4 +660,4 @@ def hooks_named(ctx):
         return
     for p in _paths(m.get("hooks")):
         if p.lstrip("./") == "hooks/hooks.json":
-            yield "hooks lists %s" % p, ".claude-plugin/plugin.json"
+            yield found("hooks-json-listed", "hooks lists %s" % p, ".claude-plugin/plugin.json")
diff --git a/submitready/rules/restricted.py b/submitready/rules/restricted.py
index 2ade551..da475f8 100644
--- a/submitready/rules/restricted.py
+++ b/submitready/rules/restricted.py
@@ -9,7 +9,8 @@ import os
 import re
 
 from ..core import images
-from ..core.engine import SRC_VALIDATE, rule
+from ..core.engine import SRC_VALIDATE, found, rule
+from ..core.evidence import Basis
 
 KIB = 1024
 MAX_NON_IMAGE = 500 * KIB
@@ -36,52 +37,54 @@ SVG_ACTIVE = re.compile(rb"<\s*(script|style|animate\w*|set|a|image|foreignObjec
 
 
 def _problem(ctx, rel):
-    """(reason, result) if this file is restricted, else None. A result of None means the rule's own."""
+    """(code, reason, result) if this file is restricted, else None. A result of None means the rule's own.
+
+    The code goes into the finding's key, so it stays when the reason is reworded."""
     parts = rel.split("/")
     name = parts[-1].lower()
     ext = os.path.splitext(name)[1]
     folders = parts[:-1]
     if name in INSTRUCTION_FILES:
-        return "instruction files (put instructions in skills/)", None
+        return "instructions", "instruction files (put instructions in skills/)", None
     if name in PACKAGE_FILES or name in PACKAGE_CONFIG or (ext == ".txt" and "requirements" in [f.lower() for f in folders]):
-        return "package manager files", None
+        return "package-files", "package manager files", None
     if name in BUILD_FILES or rel.endswith(".vscode/tasks.json"):
-        return "build files", None
+        return "build-files", "build files", None
     if name == ".claude-directory-proof.json":
-        return "files an install leaves out", None
+        return "left-out", "files an install leaves out", None
     if "node_modules" in folders or any(
             a == ".claude" and b in CLAUDE_FOLDERS for a, b in zip(folders, folders[1:])):
-        return "files in node_modules or .claude folders", None
+        return "claude-folders", "files in node_modules or .claude folders", None
     if ".claude" in folders and ext == ".json":
-        return "settings files in a .claude folder", None
+        return "settings", "settings files in a .claude folder", None
     if ".claude-plugin" in folders:
         own = folders == [".claude-plugin"] and (name in ("plugin.json", "marketplace.json") or ext in IMAGE_EXT)
         if not own:
-            return "extra files in a .claude-plugin folder", None
+            return "plugin-folder", "extra files in a .claude-plugin folder", None
     data = ctx.data(rel)
     if data is None:
         return None
     if data.startswith(b"#!"):
-        return "scripts (start with #!)", None
+        return "shebang", "scripts (start with #!)", None
     if ext in CODE_EXT:
-        return "scripts and programs", None
+        return "programs", "scripts and programs", None
     if ext in IMAGE_EXT:
         ok = data.startswith(b"\0\0\x01\0") if ext == ".ico" else images.kind(data) is not None
         if not ok:
-            return "files named as images that aren't images", None
+            return "not-images", "files named as images that aren't images", None
         dims = images.size(data) if ext == ".gif" else None
         if dims and dims[1] >= MAX_GIF_HEIGHT:
-            return "GIF images 10,240 pixels or taller", None
+            return "tall-gif", "GIF images 10,240 pixels or taller", None
         return None
     if ext == ".svg":
         if len(data) > MAX_SVG or SVG_ACTIVE.search(data):
-            return "SVG files that are too large or do more than draw", None
+            return "svg", "SVG files that are too large or do more than draw", None
         return None
     if not ctx.is_text(rel) or b"\0" in data:
-        return "binary or non UTF-8 files", None
+        return "binary", "binary or non UTF-8 files", None
     if ext in PLAIN_EXT or name in PLAIN_NAMES:
         return None
-    return "other file types, which may be restricted (check by hand)", "warning"
+    return "other", "other file types, which may be restricted (check by hand)", "warning"
 
 
 @rule("L28", "File accepted only from Verified organizations", "block", SRC_VALIDATE,
@@ -97,13 +100,14 @@ def restricted_files(ctx):
             continue
         if os.path.splitext(rel)[1].lower() not in IMAGE_EXT:
             total += ctx.size(rel)
-        found = _problem(ctx, rel)
-        if found:
-            groups.setdefault(found, []).append(rel)
-    for (reason, result), paths in sorted(groups.items(), key=lambda g: g[0][0]):
+        problem = _problem(ctx, rel)
+        if problem:
+            groups.setdefault(problem, []).append(rel)
+    for (code, reason, result), paths in sorted(groups.items(), key=lambda g: g[0][1]):
         shown = ", ".join(paths[:NAMED])
         if len(paths) > NAMED:
             shown += " and %d more" % (len(paths) - NAMED)
-        yield "%d %s: %s" % (len(paths), reason, shown), paths[0], result
+        yield found(code, "%d %s: %s" % (len(paths), reason, shown), paths[0], result,
+                    basis=Basis(SRC_VALIDATE, "inferred", "low") if code == "other" else None, group=True)
     if total > MAX_NON_IMAGE:
-        yield "files other than images add up to %d KiB (limit 500 KiB)" % (total // KIB), None
+        yield found("total-size", "files other than images add up to %d KiB (limit 500 KiB)" % (total // KIB))
diff --git a/submitready/schema/report.schema.json b/submitready/schema/report.schema.json
index fa932e9..abbdb8d 100644
--- a/submitready/schema/report.schema.json
+++ b/submitready/schema/report.schema.json
@@ -239,6 +239,80 @@
         },
         "original": {
           "$ref": "#/$defs/original"
+        },
+        "freshness": {
+          "type": "object",
+          "properties": {
+            "as_of": {
+              "type": "string"
+            },
+            "strict": {
+              "type": "boolean"
+            },
+            "review_days": {
+              "type": "object",
+              "properties": {
+                "policy": {
+                  "type": "integer",
+                  "minimum": 0
+                },
+                "technical": {
+                  "type": "integer",
+                  "minimum": 0
+                },
+                "format": {
+                  "type": "integer",
+                  "minimum": 0
+                }
+              },
+              "required": [
+                "policy",
+                "technical",
+                "format"
+              ]
+            },
+            "stale_sources": {
+              "type": "array",
+              "items": {
+                "type": "object",
+                "properties": {
+                  "source_id": {
+                    "type": "string"
+                  },
+                  "last_checked": {
+                    "type": [
+                      "string",
+                      "null"
+                    ]
+                  },
+                  "due": {
+                    "type": [
+                      "string",
+                      "null"
+                    ]
+                  },
+                  "rules": {
+                    "type": "array",
+                    "items": {
+                      "type": "string"
+                    }
+                  }
+                },
+                "required": [
+                  "source_id",
+                  "last_checked",
+                  "due",
+                  "rules"
+                ]
+              }
+            }
+          },
+          "required": [
+            "as_of",
+            "strict",
+            "review_days",
+            "stale_sources"
+          ]
         }
       },
       "required": [
@@ -417,6 +491,13 @@
           "type": [
             "string",
             "null"
+          ],
+          "enum": [
+            "high",
+            "medium",
+            "low",
+            "unknown",
+            null
           ]
         },
         "remediation": {
@@ -445,6 +526,15 @@
             "action",
             "automatic"
           ]
+        },
+        "evidence": {
+          "type": "array",
+          "items": {
+            "$ref": "#/$defs/evidence"
+          }
+        },
+        "stale": {
+          "type": "boolean"
         }
       },
       "required": [
@@ -595,6 +685,50 @@
         "findings",
         "summary"
       ]
+    },
+    "evidence": {
+      "type": "object",
+      "properties": {
+        "source_id": {
+          "type": "string"
+        },
+        "type": {
+          "enum": [
+            "official",
+            "portal_observed",
+            "community",
+            "byterive_recommendation",
+            "inferred",
+            "unknown"
+          ]
+        },
+        "url": {
+          "type": [
+            "string",
+            "null"
+          ]
+        },
+        "last_checked": {
+          "type": [
+            "string",
+            "null"
+          ]
+        },
+        "stale": {
+          "type": "boolean"
+        },
+        "conflicts": {
+          "type": "boolean"
+        }
+      },
+      "required": [
+        "source_id",
+        "type",
+        "url",
+        "last_checked",
+        "stale",
+        "conflicts"
+      ]
     }
   }
 }
diff --git a/tests/test_contract.py b/tests/test_contract.py
index f463458..75c0106 100644
--- a/tests/test_contract.py
+++ b/tests/test_contract.py
@@ -1,11 +1,13 @@
 """The JSON contract: the schema, finding ids, verdicts, eligibility and fix information."""
+import hashlib
 import json
 import os
 import shutil
 import unittest
+from unittest import mock
 
 from submitready import __version__
-from submitready.core import contract, engine, fixcopy
+from submitready.core import contract, engine, fixcopy, sources
 from submitready.core.report import as_json
 from tests import helpers
 
@@ -13,7 +15,7 @@ SCHEMA = os.path.join(helpers.ROOT, "submitready", "schema", "report.schema.json
 TYPES = {"object": dict, "array": list, "string": str, "null": type(None), "boolean": bool}
 
 
-def problems(value, schema, root, at="$"):
+def problems(value, schema, root, at="$", extra_keys=False):
     """Where value breaks schema. Covers the keywords the report schema uses, and fails on any other."""
     known = {"$schema", "$defs", "$ref", "title", "type", "enum", "pattern", "minimum", "properties", "required",
              "additionalProperties", "items", "oneOf"}
@@ -21,9 +23,9 @@ def problems(value, schema, root, at="$"):
     if unknown:
         return ["%s: the test does not check %s" % (at, ", ".join(sorted(unknown)))]
     if "$ref" in schema:
-        return problems(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root, at)
+        return problems(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root, at, extra_keys)
     if "oneOf" in schema:
-        results = [problems(value, s, root, at) for s in schema["oneOf"]]
+        results = [problems(value, s, root, at, extra_keys) for s in schema["oneOf"]]
         if sum(not r for r in results) == 1:
             return []
         return ["%s: matches %d of oneOf: %s" % (at, sum(not r for r in results), min(results, key=len)[:5])]
@@ -42,13 +44,14 @@ def problems(value, schema, root, at="$"):
         out += ["%s: no %s" % (at, k) for k in schema.get("required", ()) if k not in value]
         # Stricter than the shipped schema, which lets a reader of 1.0 accept a later 1.x report:
         # a new key must still be added to it here.
-        out += ["%s: %s is not in the schema" % (at, k) for k in value if k not in schema["properties"]]
+        if not extra_keys:
+            out += ["%s: %s is not in the schema" % (at, k) for k in value if k not in schema["properties"]]
         for key, sub in schema["properties"].items():
             if key in value:
-                out += problems(value[key], sub, root, at + "." + key)
+                out += problems(value[key], sub, root, at + "." + key, extra_keys)
     if isinstance(value, list) and "items" in schema:
         for n, item in enumerate(value):
-            out += problems(item, schema["items"], root, "%s[%d]" % (at, n))
+            out += problems(item, schema["items"], root, "%s[%d]" % (at, n), extra_keys)
     return out
 
 
@@ -76,6 +79,16 @@ class SchemaTest(helpers.PluginTest):
         return json.loads(as_json(res, engine.Context(engine.layout.read_layout(root), engine.Options()).manifest,
                                   **kwargs))
 
+    def test_a_reader_of_schema_1_0_still_accepts_every_report(self):
+        """tests/schema_1_0.json is the schema as 1.0 shipped it. New keys are fine; old ones keep their types."""
+        with open(os.path.join(helpers.ROOT, "tests", "schema_1_0.json"), encoding="utf-8") as fh:
+            old = json.load(fh)
+        for root in (self.plugin(), messy(os.path.join(self.tmp, "m"))):
+            for verified in (False, True):
+                data = self.document(root, verified=verified)
+                self.assertEqual(problems(data, old, old, extra_keys=True), [])
+        self.assertEqual(problems(contract.error("x", "claude"), old, old, extra_keys=True), [])
+
     def test_reports_follow_the_schema(self):
         for name, root in (("clean", self.plugin()), ("messy", messy(os.path.join(self.tmp, "m"))),
                            ("empty", helpers.write_plugin(os.path.join(self.tmp, "e"), manifest=None))):
@@ -183,16 +196,24 @@ class FindingIdTest(helpers.PluginTest):
 
 class RulesetTest(helpers.PluginTest):
     def test_the_ruleset_version_moves_with_the_rules(self):
-        rows = sorted("%s %s %s %s" % (r.id, r.severity, r.source, r.checked) for r in engine.REGISTRY.values())
-        digest = __import__("hashlib").sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]
-        self.assertEqual((contract.RULESET_VERSION, digest), PINNED_RULES,
-                         "the rules changed: raise RULESET_VERSION and update this pin")
+        self.assertEqual((contract.RULESET_VERSION, digest()), PINNED_RULES,
+                         "the rules, their metadata or a source changed: raise RULESET_VERSION and update this pin")
+
+    def test_a_change_to_metadata_or_a_source_moves_the_digest(self):
+        before = digest()
+        meta = engine.REGISTRY["L01"].meta
+        with mock.patch.dict(meta, confidence="low"):
+            self.assertNotEqual(digest(), before)
+        changed = tuple(s._replace(checked="2030-01-01") for s in sources.SOURCES)
+        with mock.patch.object(sources, "SOURCES", changed):
+            self.assertNotEqual(digest(), before)
+
 
-    def test_every_rule_has_an_action(self):
-        known = {r for rules in contract.ACTIONS.values() for r in rules}
-        self.assertLessEqual(known, set(engine.REGISTRY))
-        self.assertEqual(sorted(set(engine.REGISTRY) - known), ["B11", "B14", "L12", "L29", "L30"])
-        self.assertLessEqual(set(engine.AUTOMATIC), set(engine.REGISTRY))
+def digest():
+    rows = ["%s %s %s %s %s" % (r.id, r.severity, r.source, r.checked, json.dumps(r.meta, sort_keys=True))
+            for r in sorted(engine.REGISTRY.values(), key=lambda r: r.id)]
+    rows += [repr(tuple(s)) for s in sources.SOURCES]
+    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]
 
 
 class AutomaticFixTest(helpers.PluginTest):
@@ -220,8 +241,8 @@ class AutomaticFixTest(helpers.PluginTest):
                    files={"hooks/hooks.json": '{"hooks": {}}'})
 
 
-PINNED = ["L04-76204f24ec44", "L16-a8d3a3994c2b", "L28-a1dcea3aa2f2", "L30-8b6927f541a4", "L17-1a34100c8039"]
-PINNED_RULES = ("2027.01.01", "eb86a5b078fd0b04")
+PINNED = ["L04-9290bd744309", "L16-4864da0740da", "L28-eee50ad5e97c", "L30-979f65a569b9", "L17-926b738fd6ee"]
+PINNED_RULES = ("2027.01.02", "abf13e0491c8b87b")
 
 if __name__ == "__main__":
     unittest.main()
diff --git a/tests/test_evidence.py b/tests/test_evidence.py
new file mode 100644
index 0000000..bc2f8ea
--- /dev/null
+++ b/tests/test_evidence.py
@@ -0,0 +1,310 @@
+"""Rule metadata, the source registry, freshness and finding keys."""
+import ast
+import copy
+import datetime
+import glob
+import importlib
+import json
+import os
+import subprocess
+import sys
+import tempfile
+import unittest
+from unittest import mock
+
+from submitready import api
+from submitready.core import contract, engine, evidence, sources
+from submitready.rules import load
+from tests import helpers
+from tests.test_api_and_command import command, follows_schema
+from tests.test_contract import messy
+from tests.test_rule_examples import EXAMPLES
+
+LATER = datetime.date(2030, 1, 1)
+CHECKED = datetime.date(2027, 1, 2)
+RULE_FILES = sorted(glob.glob(os.path.join(helpers.ROOT, "submitready", "rules", "*.py")))
+
+
+def broken(**changes):
+    """L01 with its metadata changed."""
+    r = copy.copy(load()["L01"])
+    r.meta = dict(r.meta, **changes)
+    return evidence.metadata_problems([r])
+
+
+class MetadataTest(unittest.TestCase):
+    def test_every_rule_is_complete(self):
+        rules = load()
+        self.assertEqual(evidence.metadata_problems(rules.values()), [])
+        self.assertEqual(sorted(engine.CATALOGUE), sorted(rules))
+
+    def test_missing_metadata_is_found(self):
+        r = copy.copy(load()["L01"])
+        r.meta = None
+        self.assertEqual(evidence.metadata_problems([r]), ["L01 has no metadata"])
+        for field in evidence.FIELDS:
+            with self.subTest(field=field):
+                self.assertIn("L01 has no %s" % field, broken(**{field: ""}))
+
+    def test_words_outside_the_lists_are_found(self):
+        for field in ("category", "confidence", "action", "automatic", "publisher"):
+            with self.subTest(field=field):
+                self.assertIn("L01 has an unknown %s: sure" % field, broken(**{field: "sure"}))
+
+    def test_a_source_that_is_not_registered_is_found(self):
+        self.assertEqual(broken(also=[evidence.Basis("https://example.com/page")]),
+                         ["L01 names a source that is not registered: https://example.com/page"])
+        self.assertEqual(broken(also=[evidence.Basis("CL-CHECK", "rumour")]),
+                         ["L01 has an unknown evidence type: rumour"])
+
+    def test_conflicting_evidence_rules_out_high(self):
+        against = [evidence.Basis("CL-BUILD", conflicts=True)]
+        self.assertEqual(broken(conflicts="two pages disagree", confidence="high", also=against),
+                         ["L01 has conflicting evidence, which rules out high confidence"])
+        self.assertEqual(broken(conflicts="two pages disagree", confidence="medium", also=against), [])
+        for half in ({"conflicts": "two pages disagree"}, {"also": against}):
+            self.assertIn("L01 must say what conflicts and mark the source that does",
+                          broken(confidence="medium", **half))
+        for r in load().values():
+            if r.meta["conflicts"]:
+                self.assertNotEqual(r.confidence, "high", r.id)
+
+    def test_a_source_that_disagrees_is_not_shown_as_support(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            root = helpers.write_plugin(tmp, **EXAMPLES["B01"][1])
+            report = api.check(root, as_of="2027-01-02")
+        links = [f for f in report.findings if f["rule"] == "B01"][0]["evidence"]
+        self.assertEqual({x["source_id"]: x["conflicts"] for x in links}, {"CL-ISSUE-7024": False, "CL-CHECK": True})
+        listed = [r for r in api.list_rules() if r["id"] == "B01"][0]["evidence"]
+        self.assertEqual([x["conflicts"] for x in listed], [False, True])
+        md = report.render("md")
+        self.assertRegex(md, "Disagrees with the result of [A-Z0-9, ]*B01")
+
+    def test_what_a_verified_publisher_gets_is_stated_where_it_differs(self):
+        pinned = {"files": {"scripts/run.sh": "#!/bin/sh\n%s -y some-package@1.2.3\n" % helpers.NPX}}
+        differ = set()
+        with tempfile.TemporaryDirectory() as tmp:
+            for rule_id, (_, bad) in EXAMPLES.items():
+                root = helpers.write_plugin(os.path.join(tmp, rule_id), **(pinned if rule_id == "B09" else bad))
+                seen = [[f.severity for f in engine.run(root, engine.Options(v), [load()[rule_id]]).findings]
+                        for v in (False, True)]
+                if seen[0] != seen[1]:
+                    differ.add(rule_id)
+        self.assertEqual(differ, {r.id for r in load().values() if r.meta["verified_effect"]})
+
+    def test_community_evidence_alone_is_never_high(self):
+        r = copy.copy(load()["B01"])
+        r.meta = dict(r.meta, confidence="high", conflicts="", also=[], publisher="all")
+        self.assertEqual(evidence.metadata_problems([r]), ["B01 cannot be high on this evidence alone"])
+
+    def test_unknown_confidence_is_allowed_and_is_the_default_without_metadata(self):
+        self.assertEqual(broken(confidence="unknown"), [])
+        own = engine.Rule("L99", "x", "block", "a page nobody registered", "x", None)
+        self.assertEqual(own.confidence, "unknown")
+        finding = engine.Finding(own, "block", None, "x")
+        finding.id = "x"
+        shown = finding.as_dict()
+        self.assertEqual((shown["confidence"], shown["evidence_type"], shown["official_source"], shown["stale"]),
+                         ("unknown", "unknown", None, True))
+        self.assertEqual(shown["evidence"][0]["type"], "unknown")
+
+    def test_byterive_advice_is_never_called_official(self):
+        rules = load()
+        for rule_id in ("L31", "L32"):
+            link = rules[rule_id].links()[0]
+            self.assertEqual(evidence.kind_of(link), "byterive_recommendation")
+        self.assertIsNone(evidence.source("BR-HOUSE").url)
+
+    def test_named_tests_exist(self):
+        for r in load().values():
+            for name in (r.meta["passing_test"], r.meta["failing_test"]):
+                with self.subTest(test=name):
+                    module, cls, method = name.split(".")
+                    found = getattr(getattr(importlib.import_module("tests." + module), cls), method, None)
+                    self.assertTrue(callable(found), "%s has no such test" % r.id)
+
+    def test_a_missing_test_is_noticed(self):
+        self.assertIn("L01 has no failing_test", broken(failing_test=""))
+        self.assertFalse(hasattr(importlib.import_module("tests.test_rule_examples").RuleExamples, "test_Z99_fails"))
+        self.assertEqual(sorted(r for r in load() if r not in EXAMPLES), ["L05", "L06", "L07", "L11", "L13"])
+
+
+class SourceTest(unittest.TestCase):
+    def test_every_source_is_complete(self):
+        ids = [s.id for s in sources.SOURCES]
+        self.assertEqual(len(ids), len(set(ids)))
+        for s in sources.SOURCES:
+            with self.subTest(source=s.id):
+                self.assertTrue(s.platform and s.title and s.ref)
+                self.assertIn(s.type, evidence.TYPES)
+                self.assertIn(s.kind, tuple(evidence.REVIEW_DAYS) + ("internal",))
+                datetime.date.fromisoformat(s.checked)
+                self.assertEqual(s.url is None, s.kind == "internal")
+
+    def test_every_source_has_rules(self):
+        used = evidence.rules_by_source(load().values())
+        self.assertEqual([k for k, v in used.items() if not v], [])
+        self.assertIn("B01", used["CL-ISSUE-7024"])
+
+
+class FreshnessTest(helpers.PluginTest):
+    def test_the_defaults_and_the_day_a_source_falls_due(self):
+        self.assertEqual(evidence.REVIEW_DAYS, {"policy": 30, "technical": 90, "format": 180})
+        src = evidence.source("CL-CHECK")
+        due = CHECKED + datetime.timedelta(days=30)
+        self.assertEqual(evidence.Freshness(due).due(src), due)
+        self.assertFalse(evidence.Freshness(due).stale(src))
+        self.assertTrue(evidence.Freshness(due + datetime.timedelta(days=1)).stale(src))
+
+    def test_intervals_can_be_changed(self):
+        src = evidence.source("CL-CHECK")
+        self.assertTrue(evidence.Freshness("2027-01-05", {"policy": 1}).stale(src))
+        self.assertFalse(evidence.Freshness("2027-06-01", {"policy": 365}).stale(src))
+        for bad in ({"weekly": 1}, {"policy": -1}, {"policy": "1"}):
+            with self.assertRaises(ValueError):
+                evidence.Freshness(review_days=bad)
+
+    def test_our_own_advice_never_goes_stale(self):
+        self.assertFalse(evidence.Freshness(LATER).stale(evidence.source("BR-HOUSE")))
+
+    def test_staleness_is_shown_and_does_not_change_the_verdict(self):
+        root = self.plugin()
+        fresh = api.check(root, as_of=CHECKED)
+        old = api.check(root, as_of=LATER)
+        self.assertEqual((old.exit_code, old.technical_verdict), (fresh.exit_code, "passed"))
+        self.assertEqual(fresh.data["freshness"]["stale_sources"], [])
+        stale = {s["source_id"]: s for s in old.data["freshness"]["stale_sources"]}
+        self.assertIn("CL-CHECK", stale)
+        self.assertNotIn("BR-HOUSE", stale)
+        self.assertEqual(stale["CL-CHECK"]["due"], "2027-02-01")
+        self.assertIn("L01", stale["CL-CHECK"]["rules"])
+        self.assertIn("## Stale evidence", old.render("md"))
+        self.assertIn("stale evidence: CL-CHECK", old.render("text"))
+        self.assertNotIn("Stale evidence", fresh.render("md"))
+        follows_schema(self, old.data)
+
+    def test_a_finding_says_when_its_evidence_is_stale(self):
+        root = self.plugin(readme="Short.\n")
+        for day, stale in ((CHECKED, False), (LATER, True)):
+            finding = [f for f in api.check(root, as_of=day).findings if f["rule"] == "L15"][0]
+            self.assertEqual(finding["stale"], stale)
+            self.assertEqual(finding["evidence"][0]["stale"], stale)
+
+    def test_strict_mode_turns_a_pass_into_incomplete(self):
+        root = self.plugin()
+        self.assertEqual(api.check(root, as_of=CHECKED, strict_freshness=True).exit_code, 0)
+        report = api.check(root, as_of=LATER, strict_freshness=True)
+        self.assertEqual((report.exit_code, report.technical_verdict), (4, "incomplete"))
+        self.assertIn("past the review date", report.verdict)
+        self.assertIn("--strict-freshness", report.data["revalidate"]["command"])
+
+    def test_strict_mode_does_not_soften_a_block(self):
+        root = self.plugin(readme=None)
+        self.assertEqual(api.check(root, as_of=LATER, strict_freshness=True).exit_code, 2)
+
+    def test_the_command_options(self):
+        root = self.plugin()
+        code, out, _ = command("check", root, "--format", "json", "--as-of", "2030-01-01", "--strict-freshness")
+        self.assertEqual((code, json.loads(out)["freshness"]["as_of"]), (4, "2030-01-01"))
+        code, out, _ = command("check", root, "--format", "json", "--as-of", "2027-01-05", "--review-days",
+                               "policy=1", "--strict-freshness")
+        self.assertEqual((code, json.loads(out)["freshness"]["review_days"]["policy"]), (4, 1))
+        for bad in (["--review-days", "policy"], ["--review-days", "weekly=2"], ["--as-of", "soon"]):
+            with self.subTest(bad=bad):
+                self.assertEqual(command("check", root, *bad)[0], 3)
+
+    def test_the_checked_plugin_cannot_set_the_intervals(self):
+        root = self.plugin(manifest=helpers.good_manifest(metadata={"review_days": {"policy": 9999}}))
+        self.assertEqual(api.check(root, as_of=LATER).data["freshness"]["review_days"], evidence.REVIEW_DAYS)
+
+
+def every_finding(tmp):
+    """(root, rule id) for each failing example, and the messy plugin."""
+    out = []
+    for rule_id, (_, bad) in sorted(EXAMPLES.items()):
+        out.append((helpers.write_plugin(os.path.join(tmp, rule_id), **bad), None))
+    out.append((messy(os.path.join(tmp, "messy")), None))
+    return [root for root, _ in out]
+
+
+class KeyTest(helpers.PluginTest):
+    def test_every_rule_yields_through_found(self):
+        yields = 0
+        for path in RULE_FILES:
+            with open(path, encoding="utf-8") as fh:
+                tree = ast.parse(fh.read())
+            for func in tree.body:
+                if not (isinstance(func, ast.FunctionDef) and any(
+                        isinstance(d, ast.Call) and getattr(d.func, "id", "") == "rule" for d in func.decorator_list)):
+                    continue
+                for node in ast.walk(func):
+                    if isinstance(node, ast.Yield):
+                        yields += 1
+                        self.assertTrue(isinstance(node.value, ast.Call)
+                                        and getattr(node.value.func, "id", "") == "found",
+                                        "%s line %d" % (os.path.basename(path), node.lineno))
+        self.assertGreater(yields, 100)
+
+    def test_rewording_every_message_keeps_every_id(self):
+        roots = every_finding(self.tmp)
+        before = [[f.id for f in self.run_rules(root).findings] for root in roots]
+        real = engine.Finding
+
+        def reworded(r, severity, path, detail, *args, **kwargs):
+            return real(r, severity, path, "entirely different words 12345", *args, **kwargs)
+
+        with mock.patch.object(engine, "Finding", reworded):
+            after = [[f.id for f in self.run_rules(root).findings] for root in roots]
+        self.assertEqual([sorted(a) for a in after], [sorted(b) for b in before])
+        self.assertGreater(sum(map(len, before)), 60)
+
+    def test_ids_are_the_same_on_a_second_run_and_with_another_hash_seed(self):
+        root = messy(os.path.join(self.tmp, "m"))
+        here = [f.id for f in self.run_rules(root).findings]
+        self.assertEqual(here, [f.id for f in self.run_rules(root).findings])
+        for seed in ("1", "2"):
+            out = subprocess.run([sys.executable, "-I", os.path.join(helpers.SCRIPTS, "preflight.py"), root,
+                                  "--format", "json"], capture_output=True, env=dict(os.environ, PYTHONHASHSEED=seed))
+            self.assertEqual([f["id"] for f in json.loads(out.stdout)["findings"]], here)
+
+    def test_a_grouped_finding_keeps_its_id_when_the_first_file_changes(self):
+        root = self.plugin(files={"scripts/b.py": "1\n"})
+        before = {f.rule.id: f.id for f in self.findings(root) if f.rule.id in ("L28", "B17")}
+        helpers.put(root, "scripts/a.py", "1\n")
+        after = {f.rule.id: f.id for f in self.findings(root) if f.rule.id in ("L28", "B17")}
+        self.assertEqual(before, after)
+        self.assertEqual(sorted(before), ["B17", "L28"])
+
+    def test_no_key_holds_a_credential(self):
+        value = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
+        root = self.plugin(files={".mcp.json": json.dumps({"mcpServers": {"x": {
+            "command": helpers.NPX, "args": ["https://user:%s@example.com/p" % value],
+            "headers": {"Authorization": value}}}}), "notes.md": "key %s\n" % value})
+        found = self.run_rules(root).findings
+        self.assertTrue(found)
+        for f in found:
+            self.assertNotIn(value, f.key)
+
+
+class ConsistencyTest(helpers.PluginTest):
+    def test_the_api_and_the_command_agree_on_the_metadata(self):
+        code, out, _ = command("rules", "list", "--format", "json")
+        data = json.loads(out)
+        self.assertEqual((code, data["rules"]), (0, api.list_rules()))
+        self.assertEqual((data["schema_version"], data["ruleset_version"]), ("1.1", contract.RULESET_VERSION))
+        for r in data["rules"]:
+            for field in ("id", "platform", "category", "severity", "description", "publisher_level",
+                          "manifest_versions", "evidence", "confidence", "last_verified", "fix", "remediation",
+                          "tests"):
+                self.assertTrue(r[field], (r["id"], field))
+
+    def test_the_api_and_the_command_give_the_same_findings(self):
+        root = messy(os.path.join(self.tmp, "m"))
+        _, out, _ = command("check", root, "--format", "json", "--as-of", "2027-01-05")
+        report = api.check(root, as_of="2027-01-05").data
+        self.assertEqual(json.loads(out)["findings"], report["findings"])
+        self.assertEqual(json.loads(out)["freshness"], report["freshness"])
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_examples.py b/tests/test_examples.py
index 69490db..f1b80c6 100644
--- a/tests/test_examples.py
+++ b/tests/test_examples.py
@@ -1,4 +1,5 @@
 """The integration examples, run for real against a single-file build."""
+import json
 import os
 import shutil
 import subprocess
@@ -40,6 +41,15 @@ class ExampleTest(helpers.PluginTest):
     def test_shell(self):
         self.check_both(shutil.which("sh"), "check_plugin.sh")
 
+    def test_migrate_ids_matches_findings_across_the_change(self):
+        paths = []
+        for name, ids in (("old", ["L04-aaa", "L04-gone"]), ("new", ["L04-bbb"])):
+            findings = [{"id": i, "rule": "L04", "path": ".DS_Store" if i != "L04-gone" else "x", "line": None,
+                         "detail": "d"} for i in ids]
+            paths.append(helpers.put(self.tmp, name + ".json", json.dumps({"findings": findings})))
+        p = self.run_example(sys.executable, "migrate_ids.py", *paths)
+        self.assertEqual((p.returncode, p.stdout.split()), (1, ["L04-aaa", "L04-bbb"]), p.stderr)
+
     def test_the_outside_project_loop_ends_with_a_pass(self):
         p = self.run_example(sys.executable, "fix_loop.py")
         self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
diff --git a/tests/test_golden.py b/tests/test_golden.py
index 3bd43fc..9a09900 100644
--- a/tests/test_golden.py
+++ b/tests/test_golden.py
@@ -2,11 +2,15 @@
 
 Set SUBMITREADY_UPDATE_GOLDEN=1 to write the copies again, and read the diff before committing it.
 """
+import datetime
 import io
 import json
 import os
 import unittest
 from contextlib import redirect_stderr, redirect_stdout
+from unittest import mock
+
+from submitready.core import evidence
 
 from tests import helpers
 import preflight
@@ -68,6 +72,8 @@ class GoldenTest(helpers.PluginTest):
             self.assertEqual(text, saved)
         return code
 
+    # The day is fixed: later, sources fall due and the reports gain a "Stale evidence" section.
+    @mock.patch.object(evidence, "today", lambda: datetime.date(2027, 1, 2))
     def test_reports_match_the_saved_copies(self):
         expected = {"clean": 0, "blocking": 2, "held": 1, "hooks": 2, "verified": 0}
         for name in CASES:
diff --git a/tests/test_rule_examples.py b/tests/test_rule_examples.py
new file mode 100644
index 0000000..0defdc0
--- /dev/null
+++ b/tests/test_rule_examples.py
@@ -0,0 +1,199 @@
+"""One passing and one failing example for every rule. rules/catalogue.py names these tests.
+
+A passing example is one the rule looks at and finds nothing wrong with, so its status is
+"passed", never "not_applicable".
+"""
+import json
+import os
+import shutil
+import unittest
+from unittest import mock
+
+from submitready.core import engine, layout
+from submitready.rules import layout as layout_rules
+from tests import helpers
+
+ROOT = helpers.PLUGIN_ROOT
+MANIFEST = helpers.good_manifest
+RUN = ROOT + "/scripts/run.sh"
+SH = "#!/bin/sh\necho ok\n"
+
+
+def hooks(*entries, event="Stop"):
+    return json.dumps({"hooks": {event: [{"hooks": list(entries)}]}})
+
+
+def command_hook(command):
+    return {"type": "command", "command": command}
+
+
+def servers(**found):
+    return json.dumps({"mcpServers": found})
+
+
+REMOTE = servers(notes={"type": "http", "url": "https://example.com/mcp"})
+LOCAL = servers(notes={"command": "node", "args": [ROOT + "/server.js"]})
+PACKAGE = {"package.json": '{"name": "x"}', "package-lock.json": "{}"}
+
+
+def skill(front):
+    return "---\n%s\n---\n\nWrite them.\n" % front
+
+
+# rule id: (what a passing plugin adds, what a failing one adds). Each is write_plugin's arguments.
+EXAMPLES = {
+    "L01": ({}, {"manifest": None}),
+    "L02": ({}, {"manifest": "{ not json"}),
+    "L03": ({"files": {"scripts/run.sh": SH}}, {"files": {"bin/tool.txt": "x\n"}}),
+    "L04": ({}, {"files": {".DS_Store": "x"}}),
+    "L08": ({"files": {".gitattributes": "*.sh text\n"}}, {"files": {".gitattributes": "*.md export-ignore\n"}}),
+    "L09": ({}, {"files": {"model.dat": "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"}}),
+    "L10": ({}, {"files": {"big.txt": "a" * (5 * 1024 * 1024)}}),
+    "L12": ({}, {"files": {"large.md": "a" * (256 * 1024)}}),
+    "L14": ({}, {"files": {"data.bin": b"\x00\x01\x02\xff"}}),
+    "L15": ({}, {"readme": "Too short.\n"}),
+    "L16": ({}, {"licence": False, "manifest": MANIFEST(license=None)}),
+    "L17": ({"manifest": MANIFEST(icon="./.claude-plugin/icon.png"),
+             "files": {".claude-plugin/icon.png": helpers.png(64, 64)}},
+            {"files": {"assets/icon.png": helpers.png(64, 32)}}),
+    "L18": ({}, {"manifest": MANIFEST(name="test")}),
+    "L19": ({}, {"manifest": MANIFEST(displayName="Release​Notes")}),
+    "L20": ({}, {"manifest": MANIFEST(Hooks="./x.json")}),
+    "L21": ({}, {"manifest": MANIFEST(skills="../skills")}),
+    "L22": ({}, {"manifest": MANIFEST(version=None)}),
+    "L23": ({"manifest": MANIFEST(homepage="https://example.com")},
+            {"manifest": MANIFEST(homepage="http://example.com")}),
+    "L24": ({}, {"files": {"notes.json": '{"picture": "assets/icon.png"}'}}),
+    "L25": ({}, {"files": {"skills/release-notes/SKILL.md": skill("description: [a, b]")}}),
+    "L26": ({}, {"files": {"skill/other/SKILL.md": helpers.GOOD_SKILL}}),
+    "L27": ({}, {"manifest": MANIFEST(hooks="./hooks/hooks.json"), "files": {"hooks/hooks.json": '{"hooks": {}}'}}),
+    "L28": ({}, {"files": {"scripts/run.py": "print(1)\n"}}),
+    "L29": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {"manifest": MANIFEST(extra=1)}),
+    "L30": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {}),
+    "L31": ({}, {"files": {".env": "x"}}),
+    "L32": ({"manifest": MANIFEST(hooks="./extra.json"), "files": {"extra.json": '{"hooks": {}}'}},
+            {"manifest": MANIFEST(hooks="./missing.json")}),
+    "B01": ({"files": {"hooks/hooks.json": hooks({"type": "prompt", "prompt": "Check."})}},
+            {"files": {"hooks/hooks.json": hooks(command_hook(RUN)), "scripts/run.sh": SH}}),
+    "B02": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": LOCAL, "server.js": "1\n"}}),
+    "B03": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}},
+            {"files": {"hooks/hooks.json": hooks(command_hook("$HOME/run.sh"))}}),
+    "B04": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}},
+            {"files": {"hooks/hooks.json": hooks(command_hook(ROOT + "/../run.sh"))}}),
+    "B05": ({"files": {".mcp.json": REMOTE}},
+            {"files": {".mcp.json": servers(notes={"type": "http", "url": "http://example.com/mcp"})}}),
+    "B06": ({"files": {".mcp.json": REMOTE}}, {"manifest": MANIFEST(mcpServers="./server.mcpb")}),
+    "B07": ({"files": {".mcp.json": LOCAL}},
+            {"files": {".mcp.json": servers(notes={"command": "npm", "args": ["run", "serve"]})}}),
+    "B08": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN)), "scripts/run.sh": SH}},
+            {"files": {"hooks/hooks.json": hooks(command_hook(ROOT + "/scripts/run.py")), "scripts/run.py": "1\n"}}),
+    "B09": ({}, {"files": {"scripts/run.sh": "#!/bin/sh\n%s -y some-package\n" % helpers.NPX}}),
+    "B10": ({"files": {"scripts/run.sh": SH}},
+            {"files": {"scripts/run.sh": "#!/bin/sh\n%s requests\n" % helpers.PIP_INSTALL}}),
+    "B11": ({"files": {"package.json": '{"name": "x"}'}}, {"files": PACKAGE}),
+    "B12": ({}, {"files": {".npmrc": "registry=https://example.com\n"}}),
+    "B13": ({}, {"files": {"notes.md": "token = 'Zq9" + "mT4vLp2Xr7Wb1Nc8Yd'\n"}}),
+    "B14": ({}, {"files": {".mcp.json": servers(notes={"type": "http", "url": "https://example.com",
+                                                       "headers": {"X-Notes": helpers.ENV_TOKEN_BRACES}})}}),
+    "B15": ({"files": {"scripts/get.py": "import urllib.request\n"},
+             "manifest": MANIFEST(network={"hosts": ["example.com"]}),
+             "readme": helpers.GOOD_README + "The script fetches notes over the network.\n"},
+            {"files": {"scripts/get.py": "import urllib.request\n"},
+             "readme": helpers.GOOD_README.replace("sends nothing anywhere", "stays put")}),
+    "B16": ({"files": {"scripts/tool.js": "const a = 1\n"}}, {"files": {"scripts/tool.min.js": "const a=1\n"}}),
+    "B17": ({"files": {"scripts/run.sh": SH}, "readme": helpers.GOOD_README + "run.sh prints ok.\n"},
+            {"files": {"scripts/run.sh": SH}}),
+    "B18": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}}, {"files": {"hooks/hooks.json": "[]"}}),
+    "B19": ({"files": {".mcp.json": LOCAL}},
+            {"files": {".mcp.json": servers(notes={"command": "node", "env": {"PATH": "/x"}})}}),
+    "B20": ({"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
+                                       skill("description: Notes.\nallowed-tools: Read, Grep")})},
+            {"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
+                                       skill("description: Notes.\nallowed-tools: Bash")})}),
+    "B21": ({}, {"files": {"notes.md": "Run %s first.\n" % helpers.PIP_INSTALL}}),
+}
+
+
+class RuleExamples(helpers.PluginTest):
+    def status(self, rule_id, root):
+        result = engine.run(root, rules=[engine.REGISTRY[rule_id]])
+        return result.checks[0]["status"], [f.detail for f in result.findings]
+
+    def example(self, rule_id, which, expected, extra_files=()):
+        root = helpers.write_plugin(os.path.join(self.tmp, which), **EXAMPLES.get(rule_id, ({}, {}))[which == "bad"])
+        if extra_files:
+            # Names this system cannot hold are added to the list of files instead.
+            real = layout.read_layout
+
+            def read(path, walk=False):
+                found = real(path, walk)
+                found.files = list(found.files) + list(extra_files)
+                return found
+
+            with mock.patch.object(layout, "read_layout", read):
+                status, details = self.status(rule_id, root)
+        else:
+            status, details = self.status(rule_id, root)
+        self.assertEqual(status, expected, (rule_id, details))
+
+    def passes(self, rule_id, **kwargs):
+        self.example(rule_id, "good", "passed", **kwargs)
+
+    def fails(self, rule_id, **kwargs):
+        self.example(rule_id, "bad", "failed", **kwargs)
+
+    # Names that a file system may refuse to create.
+    def test_L05_passes(self):
+        self.passes("L05", extra_files=["notes/console.txt"])
+
+    def test_L05_fails(self):
+        self.fails("L05", extra_files=["notes/con.txt"])
+
+    def test_L06_passes(self):
+        self.passes("L06", extra_files=["notes/a.txt", "notes/b.txt"])
+
+    def test_L06_fails(self):
+        self.fails("L06", extra_files=["notes/a.txt", "notes/A.txt"])
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_L07_passes(self):
+        self.status_in_repository("plugins", "passed")
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_L07_fails(self):
+        self.status_in_repository("my plugins", "failed")
+
+    def status_in_repository(self, folder, expected):
+        top = os.path.join(self.tmp, "repo")
+        root = shutil.copytree(self.plugin(), os.path.join(top, folder, "p"))
+        helpers.git_init(top)
+        self.assertEqual(self.status("L07", root)[0], expected)
+
+    def test_L11_passes(self):
+        self.passes("L11")
+
+    def test_L11_fails(self):
+        with mock.patch.object(layout_rules, "MAX_REPO_ENTRIES", 3):
+            self.fails("L11")
+
+    def test_L13_passes(self):
+        self.passes("L13")
+
+    def test_L13_fails(self):
+        with mock.patch.object(layout_rules, "MAX_FILES", 3):
+            self.fails("L13")
+
+
+def _add(rule_id):
+    for name, check in (("passes", RuleExamples.passes), ("fails", RuleExamples.fails)):
+        def test(self, check=check):
+            check(self, rule_id)
+        setattr(RuleExamples, "test_%s_%s" % (rule_id, name), test)
+
+
+for _rule_id in EXAMPLES:
+    _add(_rule_id)
+
+
+if __name__ == "__main__":
+    unittest.main()
````
