# SubmitReady

SubmitReady checks a Claude plugin against the Claude plugin directory's
submission rules before you submit it, so the developer portal's Validate step
and the scan after it hold no surprises. It gives you a findings table where each
finding is marked the way the portal marks it (Validation stops, Blocks, Will be
refused, Held for review, Warning or Note), with a fix step for each, and it can
write a fixed copy of the plugin to a new folder without touching the original.

Existing tools such as `claude plugin validate` check that the manifest and
files are well-formed. SubmitReady checks the directory's own checklist on top of
that: folder layout, system files, `.gitattributes`, file size and count, binary
files, README length, licence, the listing icon, name rules, hooks, local
servers, package launchers, credentials and network use the README doesn't
mention.

## Use it

Install the plugin and ask Claude something like "is my plugin ready to submit?"
or "why did the portal hold my plugin?". The `plugin-preflight` skill runs the
check and walks you through the fixes.

You can also run the checker yourself with Python 3.11 or later. It uses only
the standard library, so there is nothing to install.

```bash
python3 scripts/preflight.py path/to/your-plugin
python3 scripts/preflight.py path/to/your-plugin --format json --out report.json
python3 scripts/preflight.py path/to/your-plugin --fix-to path/to/new-folder
python3 scripts/preflight.py --list-rules
```

Add `--verified` if your organization has Verified status in the developer
portal. Command hooks, local servers and pinned packages are then reported as
allowed or held instead of blocking, and scripts and other restricted files are
not reported. Without it, those files block.

Exit codes: 0 nothing blocks or holds, 1 a reviewer hold, 2 something blocks,
stops validation or would be refused, 3 the folder could not be checked.

## What it runs, reads and writes

Everything runs on your computer and nothing is sent anywhere. These scripts
import no network modules and install nothing.

- **scripts/preflight.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
- **scripts/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
- **scripts/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
- **scripts/rules_layout.py:** layout, manifest, name, README, licence, icon and file rules.
- **scripts/rules_behaviour.py:** hooks, servers, launchers, installs, credentials, network and readable-code rules.
- **scripts/rules_restricted.py:** files the directory accepts only from Verified organizations.
- **scripts/rules_config.py:** hook file, server environment, tool-approval, manifest field and policy text rules.
- **scripts/images.py:** reads image sizes and checks that images are whole files.
- **scripts/report.py:** writes the Markdown, text or JSON report.
- **scripts/fixcopy.py:** writes the fixed copy to a new folder.
- **scripts/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.

The report masks anything that looks like a credential: it shows only the first
four characters and the length.

## What the fixed copy changes

The copy goes to a folder that must not exist yet, outside the plugin. It only
makes changes that can't alter what the plugin does: it leaves out macOS and
Windows system files and links, removes export and filter lines from
`.gitattributes`, moves a top-level `bin/` folder to `scripts/` and updates
`${CLAUDE_PLUGIN_ROOT}/bin/` paths, copies a square icon to `.claude-plugin/` (pointing
an existing icon field at it), and removes a hooks entry that names `hooks/hooks.json`. Everything else
needs your decision, and the report says how to fix it.

## Where the rules come from

The rules follow these pages, read on 31 December 2026, summarised in our own words:

- [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
- [Plugins reference: manifest fields](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Build a plugin: top-level bin/ folder](https://claude.com/docs/plugins/build)
- [Plugin directory issue 7024](https://github.com/anthropics/claude-plugins-official/issues/7024),
  where plugin authors report the portal refusing command hooks and local MCP
  servers from organizations without Verified status. The published checklist
  doesn't list that rule, so the report says it is reported.

The rule about files accepted only from Verified organizations (L28) is not on
those pages. It comes from a report the portal's Validate button showed on
31 December 2026. SubmitReady doesn't check these parts of it: files named in a
shell or interpreter command, code outside fenced blocks, settings inside JSON
files, command and agent Markdown with hooks or tool grants, unread
`hooks.json`, `.lsp.json`, `monitors.json` or `.mcp.json` files, `egress/` and
`output-styles/`, images that hide a zip archive, `@` marks and lines the
warnings ask you to remove.

One portal finding isn't checked at all: "May use a credential from the user's
machine" can be raised for a plugin where SubmitReady finds nothing, and what
triggers it there isn't known. SubmitReady's own credential rule (B14) covers
only environment variables that are sent or passed to a server.

SubmitReady itself is made of Python scripts, so only a Verified organization can
publish it.

Two checks are house rules rather than directory rules: a square listing icon,
and a README line for every script.

SubmitReady is a local copy of the directory's checks, not a replacement for
them. The portal's Validate button has the final word, and the security scan
after you submit is not covered. Run Validate before you submit.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

The tests build small dummy plugins in temporary folders, including ones shaped
like plugins the directory has sent back, and check that SubmitReady passes its
own check.

## Submitting SubmitReady

[docs/submission.md](docs/submission.md) lists what the portal asks for.

## Live tests

[docs/live-tests.md](docs/live-tests.md) is the runbook for comparing
SubmitReady with the portal's Validate on real repositories, and holds the
results of a read-only run on five earlier Byterive plugins.

## Licence

MIT. See LICENSE.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
