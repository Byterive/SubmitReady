---
title: Phase 4A evidence review
summary: What was read, what it supports and what conflicts.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Evidence review (2027-01-02)

## Pages downloaded and what was taken

Read by searching for the passages used, not whole, except the checklist sections named.

| Page | Used for |
| - | - |
| Pre-submission checklist (unchanged; install, pinning and MCP sections reread) | B05, B10, B19, B20, L09, L15, L19 |
| Manifest reference (unchanged) | L21, L29 |
| MCP documentation | B05, B25 |
| Loading and host-marketplace pages | L09 |
| Components page | B23, L29 |
| Mods reference | L33 |
| Hooks reference | hook type names |
| Software Directory Policy | B24 (2F), B25 (3A) |
| Git attributes | L08 |
| Issue 7024 (unchanged since 2026-12-27) | B22, B23, L33, L34 |

Six sources were added: CL-MCP, CL-MODS, CL-LOADING, CL-COMPONENTS, CL-POLICY, GIT-ATTR.

## Conflicts kept

| Rule | Conflict |
| - | - |
| B01, B02, B11, L24, L28 | as in Phase 3 |
| L17, L30 | listing field in the reference; one publisher reports the field flagged |
| L33 | checklist accepts a modules array; publishers report mods refused |
| B05 | Claude Code accepts streamable-http; checklist lists three types. Noted, not marked as a conflict: the pages answer different questions |

## Not supported

- **L14 and .ico:** the portal text quoted in the issue lists ICO among images in its Verified-only file rule. The checklist still holds .ico. Nothing changed.
- **B20 for uv:** the limit appears only in the npm lockfile section.

No community report was turned into a blocking rule in this phase.
