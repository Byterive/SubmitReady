# Phase 2 correction (2027-01-02)

Made after the independent review, before the branch was pushed. Commit a56592b.

## The finding

`--out` was protected only against the original plugin. With `--fix-to F --out F/.claude-plugin/plugin.json --replace` the report overwrote the corrected manifest.

Now a report is never written inside the original plugin or the fixed copy:

- `check(..., report_path=...)` refuses before the copy is made, so a refused run leaves nothing behind.
- `Report.write()` checks both folders again when writing.
- Folders are compared on disk as well as by name, which covers links, junctions and differences in capitals.

## Remaining issues fixed at the same time

| issue | before | now |
|-|-|-|
| Every file of the plugin ignored by Git | 0 files, "no plugin.json", exit 2 | files read from disk and checked; verdict says Git ignores the folder; never better than exit 4 |
| Fixed copy written inside a repository that ignores the place | copy could be checked with files missing | the copy is always read from disk |
| Server `command` that is not text | turned into text, unreported | L32 hold; B02 blocks as before |
| Folder name that looks like a credential | printed in paths | masked in every report and message; `Report.source` keeps the real path |
| plugin.json with half a surrogate pair, rewritten by --fix-to | exit 3 | written with the value kept |
| Bytes that are not UTF-8 in a rewritten script or .gitattributes | replaced, so the copy was corrupted | kept byte for byte |
| File name that is not UTF-8, on Linux, in a repository | silently left out of the check | checked |

## Behaviour changes

- An ignored plugin that is otherwise clean goes from exit 2 to exit 4. It is still not a pass: the repository would not hold it.
- A server with a non-text `command` is now held (exit 1 when nothing blocks).
- A masked `revalidate.command` cannot be run as printed; the note beside it says so.
- `confidence` is typed `string or null` in the schema, ahead of Phase 3.

## Tests

272 on Windows (3.11, 3.13, 3.14) and Linux (3.14). The 17 new tests are in tests/test_output_and_paths.py; 23 cases failed or errored before the fix, and the Linux file name test fails when its one-line fix is undone.
