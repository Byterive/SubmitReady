---
title: Phase 4A remaining issues
summary: What is not done or not known after Phase 4A.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Remaining issues

## Waiting on you or the portal

- The three probe plugins have not been run through Validate, so B01 and B02 are unchanged. B01 checks command hooks only, while quoted portal text covers every type.
- The portal report expires for freshness on 2027-01-30.

## Seen in the documentation, not built (not approved)

- A component path holding a backslash is rejected on macOS and Linux.
- Claude Code skips servers with reserved names such as workspace.
- headersHelper runs a command; no rule reads it.
- Paths under experimental.themes and experimental.monitors are not checked by L21.
- .mcp.json entries of type sdk are skipped by Claude Code; B05 reports them.

## Limits

- L09's idea of "loaded" does not follow imports.
- The fixed copy does not remove ident, working-tree-encoding or eol lines.
- Indented Markdown code blocks still count as README words.
- The directory's word count and writing-system test are unknown.
- macOS is untested. Linux was tested on 3.14 locally; CI covers 3.11 and 3.13.
- GitHub Actions warns that two actions target Node.js 20.
- The repository is over 500 KiB (see DISTRIBUTION-PROPOSAL.md).
