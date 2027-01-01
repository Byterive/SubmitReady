# Remaining issues

## Waiting for you

- Run the three probe plugins through Validate before Phase 4 ([VALIDATE-DUMMIES.md](VALIDATE-DUMMIES.md)). B01 and B02 are unchanged until then.

## Shipping

- The repository root is the plugin, so every committed file ships with it. Files other than images were 180 KiB on main, 514 KiB at the end of Phase 1 and 596 KiB before these documents and about 790 KiB with them; the directory's limit without Verified status is 500 KiB. I did not report this at the end of Phase 1. It matters only if this branch is merged and the full plugin submitted without Verified status, which its scripts already rule out. The documents under docs/multiplatform are the largest part.
- Nothing is on PyPI, and the name there is not checked. The single-file build is not signed.
- README.md has no install instructions for the package, to keep the text the policy check reads short. They are in [CLI-REFERENCE.md](CLI-REFERENCE.md).

## Behaviour

- `python -m submitready` is not safe from an untrusted folder; see the command line reference.
- The plugin folder's own path is printed as given, even if a folder name looks like a credential.
- A plugin folder that Git ignores, inside a repository, is reported as 0 files and "no plugin.json". It does not pass, but the message does not say why. This predates Phase 2.
- `--fix-to` exits 3 if it has to rewrite a plugin.json that holds half a surrogate pair. This predates Phase 2.
- Evidence type is set per rule, with overrides for the SubmitReady opinions found so far. A per-finding review is Phase 3.
- A server `command` that is not text is turned into text and not reported. LSP server fields are not type-checked.
- A finding id that has no rule key changes if the message is reworded. A Windows junction and a symbolic link give different ids.
- `line` is set by four rules only. `confidence` is always null. Several rules share one "last verified" date.
- `remediation` and evidence types live in tables beside the engine, not in each rule (Phase 3).

## Code

- submitready/rules/layout.py and behaviour.py are over the 400-line budget, as before the move.

## Not tested

macOS; Linux on 3.11 and 3.13; pipx on Linux; the Node.js example on Linux; CI for this branch.
