---
title: JSON contract, schema 1.1
summary: Fields of the JSON report, finding ids, evidence and confidence.
keywords: [json, schema, confidence]
status: final
updated: 2027-01-02
---

# JSON contract, schema version 1.1

The schema is `submitready/schema/report.schema.json`. It has two shapes: a report, and an error (exit code 3).

## Versions

| field | changes when |
|-|-|
| schema_version | a field is added (second number); removed, renamed or retyped (first number) |
| tool_version | SubmitReady is released |
| ruleset_version | a rule is added or removed, or its severity, source or date changes; a test pins this |

The schema allows keys it does not list, so a reader holding 1.0 accepts a 1.1 report; ignore keys you don't know. The contract test is stricter and fails when a key is added without updating the schema.

## Report

| asked for | field |
|-|-|
| target platform | target |
| inspected package | package {path, name, version, files}; plugin |
| technical verdict | technical_verdict; verdict |
| publishing eligibility | eligibility {status: "unknown", reason} |
| exit code | exit_code |
| total, passed, failed, skipped, incomplete, manual | summary |
| per-rule status | checks [{rule, status, reason}]; check_counts |
| findings | findings |
| unreadable or unusable files | problems [{path, state, reason}] |
| what the caller stated | assumptions |
| revalidation | revalidate {command, note} |
| with --fix-to | fixed_copy (changes), original {path, verdict, technical_verdict, exit_code, findings, summary} |
| how old the sources are | freshness {as_of, strict, review_days, stale_sources [{source_id, last_checked, due, rules}]} |

With `--fix-to`, the top-level verdict, exit code and findings are the copy's; `original` holds the source folder's.

## Finding

| asked for | field | note |
|-|-|-|
| finding ID | id | see below |
| rule | rule, title | |
| severity | severity (and result, label) | stops, block, refused, hold, warning, note |
| affected file | path | null for the whole plugin |
| line | line | null unless the rule knows it: L08, L25, B13, B14 |
| problem | detail | credentials masked |
| recommended fix | fix | for people |
| automatic fix | remediation {action, automatic} | action: add, edit, remove, move, rename, replace, review. automatic: yes, conditional, no |
| evidence type | evidence_type | official_documentation, portal_observed, community_report, submitready_rule, unknown |
| official source | official_source | null unless the source is official documentation |
| source | source | the rule's page; a finding that is SubmitReady's own opinion inside that rule has evidence_type submitready_rule and no official_source |
| last verified | checked | the day the rule was last compared with its sources. The top-level `checked` is the oldest |
| confidence | confidence | high, medium, low or unknown; see below |
| evidence | evidence [{source_id, type, url, conflicts, last_checked, stale}] | type: official, portal_observed, community, byterive_recommendation, inferred, unknown |
| stale | stale | true when a source behind the finding is past its review date |

## Revalidation

`revalidate.command` uses the installed `submitready` command. Without an install, as in the Claude plugin, replace `submitready check` with `python scripts/preflight.py`.

## Ids

`<rule>-<12 hex>`, with `-2`, `-3` for findings that share rule, file and key. The id is made from the rule, the path and a key the check states, not from the message, so rewording does not change it. The same plugin gives the same ids in any folder, on Windows and Linux, and inside or outside Git. An id changes when the file is renamed or the thing found changes. Findings about several files (L28's groups, B17's script list) leave the path out.

## Evidence and confidence

`conflicts` on an evidence link means that source does not agree with the result. It is never support.

Confidence is about SubmitReady's claim: that what the rule reports is what the source says, and matters the way the result says. It is set by hand for each rule or finding.

| Value | Criteria |
| - | - |
| high | A source states the condition and the consequence outright, the check tests it directly, and the source was compared. For a SubmitReady rule: a direct test of a fact about the files. |
| medium | A source states the requirement, but the check is an interpretation or a pattern, or the result goes further than the source, or sources conflict. |
| low | Only community reports, or a broad word or pattern list. |
| unknown | No evidence located, or not compared. Also the default for a rule without metadata. |

`evidence_type` keeps the words of 1.0: byterive_recommendation and inferred both appear as submitready_rule. The `evidence` list carries the exact type.

## Error

    {"schema_version": "1.1", "tool_version": "...", "ruleset_version": "...", "target": "...",
     "error": "...", "exit_code": 3, "technical_verdict": "not_run",
     "eligibility": {...}, "verdict": "Not checked: ..."}
