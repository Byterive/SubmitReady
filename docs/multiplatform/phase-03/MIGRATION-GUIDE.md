**Superseded on 2027-01-02:** the current page is [docs/migration.md](../../migration.md).

# Migration to schema 1.1

## Finding ids changed once

Before, an id was made from the rule, the path and the message with its numbers blanked, so rewording a message changed it. Now it is made from the rule, the path and a key each check states (`<rule>-<12 hex>`, with `-2`, `-3` for findings that share all three). Findings about several files (L28's groups, B17's script list) leave the path out, so adding a file that sorts first keeps the id.

To carry a saved list of accepted findings over, make a 1.0 report (the version before this change) and a 1.1 report of the same unchanged files:

    python examples/migrate_ids.py old.json new.json

It prints `old new` pairs, matched on rule, path, line and message, which did not change in this release. Exit 1 means some old finding had no match. Tried on a plugin with 18 findings: all matched.

Nearly every id changes. A finding whose key is the same as its old wording, such as some B05 ones, can keep its id.

## Other changes a caller may notice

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
