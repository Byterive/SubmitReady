# SubmitReady Lite

Check a Claude plugin before you submit it to the plugin directory.

This is the text-only edition of SubmitReady. It has no scripts and no hooks: Claude reads your plugin's files and follows written checklists. The full edition, a checker you run with Python that gives the same answer every time and can write a fixed copy, is at [Byterive/submitready](https://github.com/Byterive/submitready).

Made by [Byterive](https://byterive.com).

Version 0.1.0 · MIT · Made for Claude Code

## Use it

Run `/submitready-lite:check` in your plugin's folder, or ask "is my plugin ready to submit?". You get a table of findings, each with the file and a fix, and a list of what was not checked.

## What it includes

- **Command** check: starts a review of one plugin folder.
- **Skill** plugin-preflight: the steps and the checklists.
- **Agent** submission-reviewer: reads files only, for a second look.

## This edition or the full one

| | Lite | Full |
|---|---|---|
| How it checks | Claude reads files | a Python program |
| Same answer every run | no | yes |
| Exact file and folder sizes, image dimensions | not checked | checked |
| Writes a fixed copy | no | yes |
| Needs Python | no | yes |

## Limits

The checklists come from the published pre-submission checklist and from reports the portal's Validate button showed on 31 December 2026. A review can miss things. Validate in the developer portal has the final word, and the security scan after you submit is not covered.

Independent project by Byterive. Not affiliated with or endorsed by Anthropic.
