---
title: Migration
summary: What changes for callers between versions: exit codes, new rules, finding ids.
keywords: [migration, ids, exit codes]
status: final
updated: 2027-01-02
---

# Migration

## Rule set 2027.01.02.1

The schema stays 1.1. Finding ids of findings that are still reported do not change, except the ones listed here.

### A run can now exit lower

| Rule | Before | Now |
| - | - | - |
| L09 | every link, submodule and LFS pointer blocked | blocks only where the plugin loads the entry; elsewhere a warning. Where the content was not inspected the run exits 4 |
| L15 | inline code did not count as words | it counts. Japanese or Chinese text without spaces can be held instead of blocked |
| L19 | Japanese names (kanji with kana) and other one-language names blocked | not reported; Latin beside such a name is a warning with a new id (`mixed-latin`) |
| L21 | an https:// bundle in mcpServers was also reported here | reported by B06 only, which still blocks it |
| B19 | any server with PATH, NODE_ and the like in env | only servers started with npx or uv run |
| L29 | listing fields and top-level themes and monitors warned | notes |

### A run can now report more

| Rule | What |
| - | - |
| L08 | ident and working-tree-encoding stop validation; eol=crlf warns |
| B22, B23, B24, B25, L33, L34 | new provisional advisories, warnings only |
| B05 | same result for streamable-http, with its own explanation |

The fixed copy no longer points an existing icon field at the copied image.

A library caller's saved rule list grows from 53 to 59 ids.

## Schema 1.1 (rule set 2027.01.02)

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
