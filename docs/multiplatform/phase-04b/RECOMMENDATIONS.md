---
title: Recommendations for the remaining Phase 4A issues
summary: Seven reviewed issues and one found on the way, each reproduced, with a proposed change. Nothing is built.
keywords: [phase 4b, claude, rules, recommendations]
status: draft
updated: 2027-01-02
---

# Recommendations

Update 2027-01-02: Q68-Q75 and Q78 were approved and built in Phase 4B.1 (rule set 2027.01.02.2, see ../phase-04b1/REVIEW.md); the "today" columns below describe the code before that. Q80 waits for the probe.

Nothing here is implemented. Reproduced on 2027-01-02 with rules 2027.01.02.1 and Claude Code 2.1.357 on Windows, on copies of the control probe. Documentation read the same day. None of these changes B01 or B02. "CLI" means `claude plugin validate --profile directory`, which runs only a subset of the portal's checks.

## Summary

| Q | Issue | SubmitReady today | CLI | Proposed |
|-|-|-|-|-|
| 68 | backslash in a component path | passes | passes (on Windows) | warning |
| 69 | reserved MCP server name | nothing about the name | nothing about the name | warning |
| 70 | `headersHelper` | does not read it | lists it; rejects `${user_config.*}` | read it; block `${user_config.*}` |
| 71 | `experimental.themes` and `monitors` path form | **passes** `../x` and `themes` | fails both | block |
| 72 | `"type": "sdk"` server | blocks, with a misleading message | fails | keep block, say why |
| 73 | indented code counted as README words | **passes** 45 words that are all code | passes | do not count it |
| 74 | Node.js 20 actions | CI warning | - | update two actions |
| 75 | missing component path (found on the way) | **passes** `commands: ["./nothing/"]` | fails | block |

## Q68. Backslashes

[Plugin loading](https://code.claude.com/docs/en/plugins/loading): on macOS and Linux a component path holding a backslash anywhere is rejected, so such components load on Windows only. The checklist says nothing, so the portal's result is unknown.

Proposed: a warning on any component path in plugin.json that holds `\`. Evidence official for Claude Code, not for the directory. False positives: very low. Tests: string and list forms, forward slashes unchanged. Portal evidence: only to raise it to a block.

## Q69. Reserved MCP server names

[MCP](https://code.claude.com/docs/en/mcp): the built-in server names are reserved, "including `workspace`, `claude-in-chrome`, `computer-use`, `Claude Preview`, and `Claude Browser`", and a server using one is skipped. "Including" means the list may not be complete. Whether a plugin's server is skipped too is not stated.

Proposed: a warning for these five names, exact match. `anthropic-skills` is left out on purpose: the page says only its prompts are hidden and its tools still work. Not a block. False positives: low. Tests: each name, a near miss, `.mcp.json` and plugin.json. Portal evidence: no.

## Q70. headersHelper

[MCP](https://code.claude.com/docs/en/mcp): "Claude Code executes a `headersHelper` as an arbitrary shell command", and a plugin-provided one cannot reference `${user_config.*}`. Today no rule reads it as a command; a piped download in it draws only the word check (B21).

Proposed: (1) add it to the commands SubmitReady reads, so the existing command, path and secret rules apply; (2) block `${user_config.*}` in it; (3) leave B01 and B02 alone: it is not a hook or a local server. Risk: rules written for hook commands may flag a normal helper script, so each newly applying rule needs a test with an ordinary `node ${CLAUDE_PLUGIN_ROOT}/helper.js`. Portal evidence: would show whether the directory holds it. Monitor commands are also not read this way; that is Q78.

## Q71. Experimental themes and monitor paths

[Manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference): `experimental.themes` and a file form of `experimental.monitors` are component paths, which start with `./` and stay inside the plugin (whether they exist is Q75). L21 checks neither key. A monitor given inline is not a path.

Proposed: L21 reads both keys (top-level `themes` and `monitors` too), as a block, as for other components. False positives: low; inline monitor arrays and `experimental.evals` must be excluded. Tests: `..`, absolute, no `./`, good path, inline array, evals. Portal evidence: no.

## Q72. SDK servers

[MCP](https://code.claude.com/docs/en/mcp): Claude Code skips a `"type": "sdk"` entry in `.mcp.json`. The CLI says a plugin cannot declare one and drops it. What the portal does is not known. Today B05 says the server has "neither command nor url", or for an entry with a url, asks for another type.

Proposed: keep the block and replace the message with "a plugin cannot declare an sdk server; remove it". False positives: none known. Tests: with and without url. Portal evidence: no. This also updates the catalogue note on B05.

## Q73. Indented code blocks

The checklist says words inside code blocks do not count. `strip_blocks` removes only fenced blocks, so 45 words in a four-space block pass L15.

Proposed: L15 alone skips indented blocks as Markdown defines them: four spaces or a tab, after a blank line, outside a list. Indented text inside a list keeps counting, so nested paragraphs are not lost. Risk: a README that passes today may fail; SubmitReady's own README and the probes have no such lines. Tests: indented block, fenced block, list paragraph, lazy continuation, tabs. Portal evidence: the portal's word count is undocumented.

## Q74. Node.js 20

Read from each action's `action.yml`: `actions/checkout@v4` and `actions/setup-python@v5` run on node20; `checkout@v5` and `setup-python@v6` run on node24.

Proposed: move to `actions/checkout@v5` and `actions/setup-python@v6`, the smallest step that removes the warning (newer majors exist). Test: one green CI run on 3.11 and 3.13.

## Q75. Missing component paths

Found while reproducing Q71. No rule checks that a path named in plugin.json exists; the CLI fails such a plugin. Proposed: a block, in L21 or a new rule, for every component path that does not exist, experimental themes and monitors included. Tests: missing file, missing folder, present path, fixed copy that leaves a file out. Portal evidence: no.

## Q78. Monitor commands

A monitor runs a shell command for the whole session. `claude plugin validate` lists it; SubmitReady reads only its presence (B23, unverified publishers). Reproduced: an inline monitor piping a download into `sh` draws only B21 and B23.

Proposed: read monitor commands like headersHelper, so the command rules apply. Same risk and tests as Q70.

## Q80. A local server that does not run a file in the plugin

The checklist says to start each local server "by running a file in the plugin with plain arguments", else it is held as **MCP server command wasn't read**. B07 flags only shells and `npm run`, so a bare `release-notes-store` passes with `--verified`.

Proposed: decide after the b02 result shows how the portal treats it. Launchers such as `npx` with a pinned package have their own rules and must be excluded.

## MCP documentation (R43)

The reserved-name, `headersHelper` and sdk passages were read. The long page was searched again, not read whole, so R43 stays partial.

## When to build (Q79)

Proposed: build the approved rule changes together with the Phase 4B changes, as one ruleset version and one review. The other choice is now, as its own version. Q74 touches only CI and can go at any time.
