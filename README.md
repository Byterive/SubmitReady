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

It also reports things Claude Code itself will not load or run, such as a
component path that is not there, and says which kind each rule is.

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

### Exit codes

The first that applies wins.

| code | meaning |
| - | - |
| 3 | usage error, or the folder could not be checked |
| 2 | something blocks, stops validation or would be refused |
| 1 | held for a reviewer |
| 4 | incomplete: a check crashed or could not read what it needs |
| 0 | none of the above |

Code 0 means that every automated check ran and nothing blocks or holds. It does
not mean that the directory will accept the plugin, or that you are allowed to
publish it. A run with warnings still exits 0.

### Check statuses

Every rule ends with one status, shown in the JSON report under `checks`:
`passed`, `failed` (it found something; a finding of any result except Note),
`not_applicable`, `not_checked` (something it needs was missing, unreadable or
not valid), `error` (the rule crashed) or `manual` (no rule uses this yet).
`not_checked` and `error` are never passes: they are listed in every report,
whatever the exit code. A status says how far a check ran; a finding's result
says how serious the problem is.

### Environment files

A file named `.env`, `.env.something`, `something.env`, `.envrc`, `.dev.vars` or
`.flaskenv`, and everything in a folder with such a name, is **never opened,
printed or copied**. It is reported by name as held for a reviewer (rule L31),
because the checker can't know what is in it. Files that git ignores are not
part of the plugin and are not listed.

Templates (`.env.example`, `.env.sample`, `.env.template`, `.env.dist`,
`env.example`, `example.env` and the like) are not opened either. They are
reported as a warning, so check by hand that they hold placeholders only.

The names decide. A secret kept in a file with another name is treated as an
ordinary file, and a hard link to an environment file is not recognised.

### Evidence and how old it is

Every rule says what it rests on: an official page, Byterive's own portal report,
a community report, or SubmitReady's own advice, and how confident SubmitReady is
(`submitready rules list --format json`). Each source has the day it was read and
a review date: 30 days for submission policies, 90 for technical requirements,
180 for file formats. These intervals are SubmitReady's own, not a marketplace
requirement, and nothing is looked up online.

A source past its date is listed in the report and changes no verdict. With
`--strict-freshness`, a run that would have exited 0 exits 4 instead.
`--review-days policy=60` changes an interval and `--as-of 2027-03-01` judges on
another day.

## Documents

- [Command line reference](docs/cli-reference.md)
- [JSON contract](docs/json-contract.md)
- [Python API](docs/python-api.md)
- [Integration guide](docs/integration-guide.md)
- [Migration notes](docs/migration.md)

## What it runs, reads and writes

Everything runs on your computer and nothing is sent anywhere. These scripts
import no network modules and install nothing. The one outside program they
run is Git, looked up by full path on your PATH and never inside the folder
being checked.

- **scripts/preflight.py:** runs the package from this folder, with nothing to install.
- **scripts/build_pyz.py:** makes one file, submitready.pyz, holding the package.
- **scripts/gen_docs.py:** writes a rule reference and a source list from the code, into a folder you name.
- **submitready/api.py:** the Python API that the command line and other programs use.
- **submitready/core/contract.py:** versions, finding ids and the shape of the JSON report; the schema is in submitready/schema/.
- **examples/:** check_plugin.py, check_plugin.js, check_plugin.sh and fix_loop.py show other projects calling SubmitReady, and migrate_ids.py carries finding ids saved by an earlier version over to the current ones. Nothing runs them on its own.
- **submitready/cli.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
- **submitready/core/engine.py:** the rule engine: rule ids, results, finding keys and check statuses.
- **submitready/core/sources.py:** every source a rule rests on, and the day it was read.
- **submitready/core/evidence.py:** evidence types, confidence, review dates and the metadata checks.
- **submitready/rules/catalogue.py:** each rule's category, description, confidence, evidence and tests.
- **submitready/core/context.py:** reads files for the rules and records anything that could not be read.
- **submitready/core/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
- **submitready/rules/layout.py:** folder layout, repository and file rules.
- **submitready/rules/manifest.py:** README, licence and plugin.json rules.
- **submitready/rules/components.py:** bundled media, front matter and component names.
- **submitready/rules/behaviour.py:** hook and MCP server rules.
- **submitready/rules/packages.py:** launchers, installs and package sources.
- **submitready/rules/disclosure.py:** credentials, network use, readable code and what the README names.
- **submitready/rules/advisory.py:** provisional warnings that rest on community reports or policy text.
- **submitready/rules/runtime.py:** what Claude Code itself will not load or run, whatever the directory says.
- **submitready/rules/readers.py** and **common.py:** what the rules share.
- **submitready/rules/restricted.py:** files the directory accepts only from Verified organizations.
- **submitready/rules/config.py:** hook file, server environment, tool-approval, manifest field and policy text rules.
- **submitready/rules/inputs.py:** rules for environment files and for configuration files that can't be used.
- **submitready/core/configs.py:** loads the hook, MCP and LSP configuration files and says what is wrong with them.
- **submitready/core/redact.py:** masks anything that looks like a credential before it reaches a report or an error message.
- **submitready/core/images.py:** reads image sizes and checks that images are whole files.
- **submitready/core/report.py:** writes the Markdown, text or JSON report.
- **submitready/core/fixcopy.py:** writes the fixed copy to a new folder.
- **submitready/core/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.

The report masks anything that looks like a credential: it shows only the first
four characters and the length. Masking works by shape and by the word or flag
before a value, so read a report before you share it.

## What the fixed copy changes

The copy goes to a folder that must not exist yet, outside the plugin. It only
makes changes that can't alter what the plugin does: it leaves out macOS and
Windows system files, links and environment files (without opening them), removes export and filter lines from
`.gitattributes`, moves a top-level `bin/` folder to `scripts/` and updates
`${CLAUDE_PLUGIN_ROOT}/bin/` paths, copies a square icon to `.claude-plugin/` (without
adding or changing the icon field, which sources disagree about), and removes a hooks entry that names `hooks/hooks.json`. Everything else
needs your decision, and the report says how to fix it.

## Where the rules come from

The rules follow these pages, compared on 2 January 2027 and summarised in our own words. The rules that rest on the portal report keep its date, 31 December 2026:

- [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
- [Plugins reference: manifest fields](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Build a plugin: top-level bin/ folder](https://claude.com/docs/plugins/build)
- [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp), [Plugin components](https://code.claude.com/docs/en/plugins/components), [How plugins load](https://code.claude.com/docs/en/plugins/loading) and [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference)
- [Software Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy), for two provisional warnings
- [Git attributes](https://git-scm.com/docs/gitattributes)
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

Some checks are house rules rather than directory rules: a square listing icon,
a README line for every script, environment files (L31) and configuration files
that can't be used (L32). L32 covers `hooks/hooks.json`, `.mcp.json`,
`.lsp.json` and the files `plugin.json` names under `hooks`, `mcpServers` and
`lspServers`. Paths to skills, commands and agents are not looked up.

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
