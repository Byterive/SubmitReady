---
name: plugin-preflight
description: Check a Claude plugin against the plugin directory's submission rules before it is submitted, and explain each finding with its fix. Use when someone asks whether a plugin is ready to submit, or why the developer portal's Validate refused or held it.
---

# Plugin pre-flight check, by reading

You check a plugin by reading it. Change nothing unless the person asks.

## Steps

1. Find the plugin folder: it holds the .claude-plugin folder with plugin.json. If a repository holds several plugins, ask which one.
2. Ask whether their organization has Verified status, unless they said.
3. List every file in the folder, hidden ones included. In a Git repository, ignored files don't count.
4. Read plugin.json and the README, then go through the three checklists, one at a time: [files](files.md), [manifest and listing](manifest.md), [behaviour](behaviour.md).
5. Report a table: result, finding, file, fix. Order it: Validation stops, Blocks, Will be refused, Held for review, Warning, Note.
6. Then list, under "Not checked", everything you couldn't confirm. Say that Validate in the developer portal has the final word.

## Rules for the report

- Never say a plugin is ready just because you found nothing. Say "nothing found by reading", followed by the Not checked list.
- Show at most the first four characters of anything that looks like a credential, and tell the person to revoke a real one.
- Don't submit, publish or push anything.
