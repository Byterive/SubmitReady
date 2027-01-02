---
title: Migration
summary: What changes for callers between versions: exit codes, new rules, finding ids.
keywords: [migration, ids, exit codes]
status: final
updated: 2027-01-02
---

# Migration

## Rule set 2027.01.02.4

Coming from 2027.01.02.3. The report schema stays 1.1. 63 rules, no new rule. Finding ids of findings that are still reported do not change.

### A run can now exit higher

| Rule | Now | Case |
| - | - | - |
| B27 | 2 | a hook with no `args` (shell form) whose command uses a ${user_config.*} value; Claude Code fails the hook |
| B03, B04, B09, B10 | 2 | the problem is in the `args` of an exec-form hook, which were not read before |
| B08 | 1 | `args` name a plugin file that is not a shell script, or a folder |
| L32 | 1 | a command hook whose `args` are not a list of text values |
| L15 | 2 | a README reaches 40 words only by counting code inside block quotes |
| B12 | 2 | a package-manager settings file, where a launcher is found only in hook `args` (it was a warning) |
| L09 | 2 | a link or submodule that only hook `args` name now counts as loaded |

### A run can now report more or less, at the same exit code

| Rule | What |
| - | - |
| B15 | a headersHelper or monitor command that calls curl or a similar program, if the README says nothing about the network |
| B17 | a headersHelper or monitor the README does not mention (marked inferred) |
| B24 | a download piped into an interpreter, written in hook `args` |
| L15 | a line that continues a quoted paragraph counts, even when indented four columns |

### Reports for people

A missing component file that a check also needed to read is reported by L35 and L32. Markdown shows the two in one row and plain text shows them together with one fix. Both findings, their ids, the counts and the JSON report are unchanged.

## Rule set 2027.01.02.3

Coming from 2027.01.02.1 (2027.01.02.2 was an interim set on the development branch with the same results). The report schema stays 1.1. 63 rules (was 59). Finding ids of findings that are still reported do not change, except B05's finding for an sdk server.

### A run can now exit higher

| Rule | Now | Case |
| - | - | - |
| L35 | 2 | plugin.json names a component path that is not in the plugin (a default folder nobody named may be absent) |
| L21 | 2 | an experimental or top-level themes or monitors path, or a command map source, climbs out, is absolute or does not start with ./ |
| B27 | 2 | a headersHelper or monitor command uses a ${user_config.*} value |
| L15 | 2 | a README reaches 40 words only by counting indented code blocks |
| B03, B04, B08, B09, B10 | as the rule, B03 held | the command rules now read headersHelper and monitor commands; these findings are marked inferred |
| any command rule | 4 | a headersHelper, monitor command or monitors file that cannot be read |

### A run can now report more, at the same exit code

| Rule | What |
| - | - |
| L36 | warning: a backslash in a component path |
| B26 | warning: a reserved MCP server name |
| B12, B24 | headersHelper and monitor commands count |

### Changed findings

B05 now says that a plugin cannot declare an `sdk` server. Its key is `sdk:<name>`, so an id saved for that server changes. An sdk entry that also has a command was not reported by B05 before.

`submitready rules list --format json` and `list_rules()` give each rule an `effect`: `submission` (the directory's checks report it, as published or as publishers report; nothing is claimed about Claude Code), `runtime` (Claude Code does not load or run it; no directory result is published), `both` (the pages read say both) or `house` (SubmitReady's own check).

## Rule set 2027.01.02.1

Coming from schema 1.0 ids: migrate through rule set 2027.01.02 first (see below). This release rewords L09 and L15 messages, so matching a 1.0 report straight against a newer one leaves those unmatched.

The schema stays 1.1. Finding ids of findings that are still reported do not change, except the ones listed here.

### A run can now exit lower

Measured against rule set 2027.01.02. Treating only exit 2 as a failure lets all of these through that it used to stop.

| Rule | Was 2, now | Case |
| - | - | - |
| L09 | 0 | a link whose relative target is a file of the plugin, and that nothing loads |
| L09 | 0 | a .gitmodules file that names no folder |
| L09 | 4 | an unused link pointing outside the plugin or by an absolute path, an unused submodule, an unused Git LFS pointer |
| L15 | 0 | a README that reaches 40 words with inline code |
| L15 | 1 | a README that is long enough only when Japanese or Chinese characters are counted |
| L19 | 0 | a name in one language (kanji with kana, hangul with hanja), ordinal signs, and Latin beside a Japanese, Chinese or Korean name (now a warning) |

L21 no longer reports an https:// address ending .mcpb or .dxt; B06 still blocks it. L29 listing fields, themes and monitors are notes instead of warnings, and B19 warns about fewer servers: neither changes an exit code.

With --fix-to, a copy made from a plugin with an unused outside link or submodule can exit 0: the copy holds neither. An LFS pointer is copied, so the copy still exits 4.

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
