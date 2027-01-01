# Backward compatibility

## Unchanged

- `scripts/preflight.py` and its options; the skill's command line.
- Markdown and text reports of a single check: byte for byte, checked by the golden tests (apart from what B21 adds).
- Every existing JSON key and its type. Rule ids. Exit code meanings.
- No install is needed for the Claude plugin.

## Added

- `--target` on preflight.py.
- JSON keys at the top and in each finding ([JSON-CONTRACT.md](JSON-CONTRACT.md)).

## Changed

| change | effect |
|-|-|
| `--fix-to` reports show the original and the copy's verdicts on two lines | a script reading the one bold verdict line of the Markdown must look for "Fixed copy:" |
| JSON on standard output is written as UTF-8 bytes with LF line ends | before, Windows used the console code page and CRLF |
| HTTP hook `headers` of the wrong type: exit 4 to exit 1 | it was a crashed rule; it is now an L32 hold |
| Server `headers`, `env`, `args` of the wrong type, or a server that is not an object: can now exit 1 | before, the rules skipped them and could pass |
| An unreadable .gitattributes above the plugin: L08 is not_checked, not error | exit code stays 4 |
| Crash diagnostics name `core/x.py` or `rules/x.py` | |
| The modules in scripts/ moved into submitready/ | anything that imported them directly must change; nothing documented did |
