**Superseded on 2027-01-02:** the current page is [docs/json-contract.md](../../json-contract.md). This copy describes the Phase 2 state.

# JSON contract, schema version 1.0

The schema is `submitready/schema/report.schema.json`. It has two shapes: a report, and an error (exit code 3).

## Versions

| field | changes when |
|-|-|
| schema_version | a field is added (second number); removed, renamed or retyped (first number) |
| tool_version | SubmitReady is released |
| ruleset_version | a rule is added or removed, or its severity, source or date changes; a test pins this |

The schema allows keys it does not list, so a reader holding 1.0 accepts a later 1.x report; ignore keys you don't know. The contract test is stricter and fails when a key is added without updating the schema.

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
| last verified | checked | the date the source was read |
| confidence | confidence | always null: no rule states one yet |

## Revalidation

`revalidate.command` uses the installed `submitready` command. Without an install, as in the Claude plugin, replace `submitready check` with `python scripts/preflight.py`.

## Ids

`<rule>-<12 hex>`, with `-2`, `-3` for repeats. The same plugin gives the same ids in any folder, on Windows and Linux, and inside or outside Git. An id changes when the file is renamed or the thing found changes, not when lines move. A finding that lists several files (L28, B17) gets a new id when another file joins the list. For rules without their own key, rewording the message in a new release changes the id; `ruleset_version` does not track wording.

## Error

    {"schema_version": "1.0", "tool_version": "...", "ruleset_version": "...", "target": "...",
     "error": "...", "exit_code": 3, "technical_verdict": "not_run",
     "eligibility": {...}, "verdict": "Not checked: ..."}
