---
title: Phase 4B portal evidence workflow
summary: How to run the three probes, what to record, and how each result is read. Waiting for the portal results.
keywords: [phase 4b, portal, validate, B01, B02]
status: draft
updated: 2027-01-02
---

# Portal evidence workflow

Phase 4B is **prepared, not complete**. B01 and B02 are unchanged until these results arrive. First evidence falls due 2027-01-30.

## Probes, checked again on 2027-01-02

SubmitReady rules 2027.01.02.1 and again 2027.01.02.3 (same findings), Claude Code 2.1.357, Windows. The files match the contents printed in `../phase-02/VALIDATE-DUMMIES.md`.

| Folder (under `F:\Claude_plugins\SubmitReady\_livetest\validate-dummies\`) | SubmitReady | `claude plugin validate --profile directory` |
|-|-|-|
| `control` | exit 0, no findings | passed |
| `b01-command-hook` | exit 2: B01 blocks, B21 warns | passed |
| `b02-local-server` | exit 2: B02 blocks | passed |

Each dummy differs from the control in its plugin name, one README paragraph and one file: `hooks/hooks.json` (b01) or `.mcp.json` (b02).

## Run

Press **Validate** only, never **Submit for review**. An organization can create 10 submissions in 24 hours and saved drafts count.

1. Copy the probes out (PowerShell). robocopy exits with 1 when it copied files.

       robocopy F:\Claude_plugins\SubmitReady\_livetest\validate-dummies F:\portal-probe /E /XF INDEX.md

2. Create a private repository:

       cd F:\portal-probe
       git init -b main
       git add -A
       git commit -m "Portal probe plugins"
       gh repo create Byterive/portal-probe --private --source . --push

3. The portal reads a private repository only if your connected GitHub account can push to it, you agree to the source upload, and the Claude GitHub App is installed on it.
4. At claude.ai/directory/manage: **Submit new**, **Plugin bundle**. Repository `Byterive/portal-probe`, Plugin path `control`, Branch or tag empty. **Validate**.
5. Repeat with `b01-command-hook`, then `b02-local-server`.

### Optional: confirm the branch field

The official page already says the form takes a branch (below). To see it work:

    git switch -c release-test
    Copy-Item -Recurse control branch-only
    git add -A
    git commit -m "Branch-only probe"
    git push -u origin release-test
    git switch main

Validate Plugin path `branch-only` with Branch or tag `release-test`. The folder exists only there, so a report proves the branch was read.

## Result form

Organization: ____  Verified status (yes/no): ____  Date: ____

| Plugin path | Branch | Commit | Passed or failed | Each finding: label and exact text |
|-|-|-|-|-|
| control | | | | |
| b01-command-hook | | | | |
| b02-local-server | | | | |
| branch-only (optional) | release-test | | | |

Send a screenshot of each report.

## How each result is read

B01 is decided by `b01-command-hook`, B02 by `b02-local-server`.

| Result | Reading |
|-|-|
| control does not pass | the probe or the account is wrong; nothing is concluded about B01 or B02 |
| blocked, and the finding names the hook or the local server | the rule stays |
| passes, or only warns about it | the rule is lowered to match, with this result as evidence |
| the only finding on b02 is **MCP server command wasn't read** | the local server was not blocked at Validate; the hold is about how the command is written (the probe names a program, not a file in the plugin), so B02 does not take that level. SubmitReady's B07 does not cover this case (Q80) |
| held for a reviewer or "will be refused" because it is a command hook or a local server | the rule takes that level |
| fails only for something unrelated | inconclusive; fix the probe and run again |
| wording does not say what was refused | inconclusive; keep the rule and record the text |
| Verified status is yes | says nothing about organizations without it |

Validate does not run the security scan or the policy review, so a pass here is not a pass after submission.

One official page bears on B02 without settling it: [Publish to the directory](https://claude.com/docs/directory/publish.md) says a local MCP server is distributed through the directory by including it in a plugin bundle (read 2027-01-02). It does not mention Verified status.

The [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist.md) also sets conditions on hook and local server commands (paths from `${CLAUDE_PLUGIN_ROOT}`, no inline program, a file in the plugin for a server) in rows that do not mention Verified status. That is context for B01 and B02, not proof either way.

## After the results arrive

1. `submitready/rules/behaviour.py` and `rules/catalogue.py`: keep, lower or remove B01 and B02.
2. If the portal names hook types, extend B01 with `readers.HOOK_TYPES` and change `HookTypeTest`.
3. If a report names monitors, mods, workflows or allowed-tools, promote or drop B22, B23, L33, L34.
4. `core/sources.py`: record the report as portal_observed with its date; keep the community link and any conflict.
5. Raise `RULESET_VERSION`, update the pin in `tests/test_contract.py`, regenerate the golden files and user docs.

A community report alone never becomes an official blocking requirement.

## Release branch support (Q66)

[Submit your plugin](https://claude.com/docs/plugins/submit.md), read 2027-01-02: the Source step has **Branch or tag (optional)**, "the branch or tag that the directory follows for new versions"; empty follows the default branch. A branch name with a slash is typed in that field or entered as `owner/repo@branch`. The tracked branch can be changed later on the Settings tab; the repository and folder cannot.

So the release branch is supported and the separate repository fallback is not needed. Not yet seen in this organization's form.
