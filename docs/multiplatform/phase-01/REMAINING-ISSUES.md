---
title: Phase 1 remaining issues and open decisions
summary: Known limitations after Phase 1, and the decisions still waiting for the user.
keywords: [phase 1, limitations, questions]
status: draft
updated: 2027-01-01
---

# Remaining issues

## Decisions waiting

| id | question | options | recommended |
|-|-|-|-|
| Q36 | merge PR #12 | yes; no | yes |
| Q55 | result for an unusable configuration file (L32) | keep hold; block; test in Validate first; warning | keep hold: the checklist says blocks for `hooks/hooks.json` only |
| Q56 | environment templates | not opened, warning; scanned like text; not opened, hold; not opened, note | not opened, warning |
| Q57 | the dummy plugin for B01 and B02 (Q50, Q53) | I build it and you run Validate before Phase 4; leave until Phase 4 | build before Phase 4 |
| Q58 | layout of the installable package (Phase 2) | see [PHASE-02-HANDOFF.md](PHASE-02-HANDOFF.md) | move the code into a package, keep `preflight.py` |

Also still open from before: Q37, Q38, Q39, Q41, Q42.

## Known limitations

- Paths to skills, commands, agents and output styles are not checked for
  existence. Only hook, MCP and LSP configuration is.
- B14 still fails on a hook whose `headers` is not an object. It now shows as
  `error`, not as a pass.
- An unreadable `.gitattributes` above the plugin ends L08 as `error` rather
  than not_checked.
- D5: one check date for all rules. D7: the file list is read twice per run.
- D6: `rules_behaviour.py` (634 lines) and `rules_layout.py` (617) were already
  over the 400-line budget and grew slightly. Splitting them needs approval.
- The security limits in [SECURITY-REVIEW.md](SECURITY-REVIEW.md).
- With `--fix-to`, the exit code and findings describe the copy. The copy leaves
  environment files out, so it can be clean while the original still has one;
  the list of changes says so.
- `--list-rules` does not say when a rule applies.
