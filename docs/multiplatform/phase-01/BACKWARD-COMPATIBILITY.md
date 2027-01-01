---
title: Phase 1 backward compatibility
summary: What stays the same and every behaviour that changed, including one case that now gets a lower exit code.
keywords: [phase 1, compatibility, exit codes, json]
status: draft
updated: 2027-01-01
---

# Backward compatibility

## Unchanged

- The command, its options and the default target.
- All 50 rule ids and the severity names.
- Every old JSON key, with the same type.
- Markdown, text and JSON output for plugins with nothing incomplete: five
  golden plugins match the old code exactly (JSON: the old keys).
- The fixed copy's fixes.

## Read this first

**A credential inside a `.env` file now gives a lower result.** The old code
opened the file and B13 blocked (exit 2). The file is no longer opened, so the
result is the L31 hold (exit 1). A CI job that fails only on 2 now passes it.

## Changed

| change | effect |
|-|-|
| exit code 4 | new: incomplete |
| usage errors | 2 became 3 |
| failure inside the checker | 1 (a traceback) became 3 |
| a plugin that exited 0 | can now exit 1 (environment file, unusable configuration) or 4 |
| rule count | `rules` is 52: L31 and L32 added |
| new JSON keys | `exit_code`, `check_counts`, `checks`, `problems`; on exit 3, an object with `error` |
| verdict | "Not verified" when checks did not run, also beside holds; with blocks it adds how many did not run |
| verdict for L31 and L32 holds | "SubmitReady holds N items for you to check", not "a reviewer will read it first" |
| `--fix-to` | keeps what was not checked in the original, so the copy can't turn it into a pass |
| L11 | not_checked when git cannot list the repository |
| report | a "Not checked" section when something was not covered |
| masked text | commands and URLs in findings can show `abcd...****` |
| L25 | gives the line number instead of quoting the line |
| junctions | were followed inside the folder; now a link, which L09 blocks |
| a referenced file that git ignores | was read; now reported as not in the plugin |
| unreadable `plugin.json` | was "there is no plugin.json" (L01, blocks); now incomplete |
| a hook or server running a script that is not there | passed silently; now B08 is not_checked |
| a Git checkout without a usable Git | passed silently; now L07, L08 and L09 are not_checked |
| `GIT_*` variables of the caller | ignored, except `GIT_EXEC_PATH` |

## For code that imports the scripts

There is no public Python API yet. Inside the scripts: `Context` moved to
`context.py` (still importable from `engine`), `Result` gained `checks` and
`problems`, `rule()` takes `applies`, and `fixcopy.write_copy` takes an optional
`skipped` list.
