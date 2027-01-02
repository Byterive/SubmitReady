# Portal Validate: three probe plugins

The current run steps and how results are read are in `../phase-04b/PORTAL-EVIDENCE.md` (2027-01-02), which replaces the steps below.

Purpose: find out whether the portal's Validate still blocks command hooks (rule B01) and local MCP servers (rule B02) for an organization without Verified status (Q50, Q53, Q57). Run this before Phase 4. Press **Validate** only. Do not press **Submit for review**.

The plugins are in `_livetest/validate-dummies/` on the development machine (ignored by Git). Their full contents are at the end of this page.

## What SubmitReady says today

| folder | plugin name | only difference from the control | SubmitReady | `claude plugin validate --profile directory` (2.1.357) |
|-|-|-|-|-|
| control | release-notes-probe | none | exit 0, no findings | passed, one advice about an install line |
| b01-command-hook | release-notes-probe-hook | hooks/hooks.json, one README paragraph | exit 2: B01 blocks; B21 warns | passed, same advice |
| b02-local-server | release-notes-probe-server | .mcp.json, one README paragraph | exit 2: B02 blocks | passed, same advice |

## Steps

1. Copy the folder out of SubmitReady (PowerShell):

       robocopy F:\Claude_plugins\SubmitReady\_livetest\validate-dummies F:\portal-probe /E /XF INDEX.md

   This leaves out the INDEX.md files that the local indexer writes into every folder; they are not part of the probes. robocopy exits with 1 when it has copied files.

2. Put it in a new **private** repository:

       cd F:\portal-probe
       git init -b main
       git add -A
       git commit -m "Portal probe plugins"
       gh repo create Byterive/portal-probe --private --source . --push

3. Open claude.ai/directory/manage, select **Submit new**, then **Plugin bundle**.
4. Repository `Byterive/portal-probe`, Plugin path `control`. Select **Validate**. A private repository asks you to agree to the source upload and needs the Claude GitHub App on that repository.
5. Repeat with Plugin path `b01-command-hook`, then `b02-local-server`.
6. Stop at the validation result. If the portal saved a draft, leave it or delete it. The portal allows 10 submissions in 24 hours and drafts count.
7. Fill in the table below, then send it back. Screenshots are best.

| folder | commit | date | passed or failed | each finding: label and exact text |
|-|-|-|-|-|
| control | | | | |
| b01-command-hook | | | | |
| b02-local-server | | | | |

## How the result will be read

- Control fails: the probe itself is wrong. Nothing is concluded about B01 or B02.
- A dummy is blocked for its hook or server: the rule stays as it is.
- A dummy passes, or only warns: the rule is lowered to match, with the portal result as its evidence.
- Validate runs the automated checks only. It says nothing about the policy review that follows a submission.

## Contents

### b01-command-hook/README.md

~~~
# Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.

A hook runs at the start of a session. It only prints the line: release notes probe loaded.
~~~

### b01-command-hook/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

### b01-command-hook/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe-hook",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

### b01-command-hook/hooks/hooks.json

~~~
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo release notes probe loaded"
          }
        ]
      }
    ]
  }
}
~~~

### b02-local-server/.mcp.json

~~~
{
  "mcpServers": {
    "release-notes-store": {
      "command": "release-notes-store"
    }
  }
}
~~~

### b02-local-server/README.md

~~~
# Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.

The plugin names one local server, release-notes-store, a program that must already be on your computer. It is not included here.
~~~

### b02-local-server/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

### b02-local-server/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe-server",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

### control/LICENSE

~~~
MIT License

Copyright (c) 2027 Byterive

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files, to deal in the software without restriction, provided that this notice is included in all copies. The software is provided as is, without warranty of any kind.
~~~

### control/README.md

~~~
# Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.
~~~

### control/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

### control/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

### control/skills/release-notes/SKILL.md

~~~
---
name: release-notes
description: Write short release notes from a list of changes the user pastes.
---

Group the changes into Added, Changed and Fixed. Use one plain sentence for each.
~~~

The LICENSE and skills/release-notes/SKILL.md files of the two other folders are the same as the control's.
