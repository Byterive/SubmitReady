---
title: Phase 4A rule changes
summary: Every changed or new rule, and every result that can differ.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Rule changes

| Rule | Change | Exit code can | Basis |
| - | - | - | - |
| L08 | ident, working-tree-encoding stop; eol=crlf warns | rise | inferred from Git docs, low |
| L09 | blocks where loaded, else warns | fall (2 to 0 or 4) | official |
| L15 | inline code counts; hidden-only words warn; unspaced text holds | fall | inferred for the last two |
| L19 | one-language names pass; Latin beside East Asian warns | fall | official rule, inferred warning |
| L21 | an https address ending .mcpb or .dxt in mcpServers allowed | no (B06 blocks it) | official |
| L29 | themes, monitors, listing fields are notes | no | official |
| L17, L30 | wording; conflict recorded; fixed copy leaves the icon field | no | conflicting |
| B05 | own message for streamable-http | no | official, medium |
| B10 | inferred without Verified status | no | |
| B19 | npx and uv run only | no (warning) | official |
| B20 | list items without indent read; bun lockfile inferred | rise (rare) | official |
| B22 new | allowed-tools with no install | no | community |
| B23 new | monitors | no | community |
| B24 new | fetched instructions, piped downloads | no | policy text |
| B25 new | remote server without privacy link | no | policy text |
| L33 new | mods | no | community, conflicts with checklist |
| L34 new | workflows | no | community |

B22, B23, L33 and L34 do not run with --verified.

## Runs that can now exit lower (measured)

220 runs: the Phase 3 rule fixtures and the changed cases, each with and without --verified, plain and with --fix-to.

| Case | Check | --fix-to |
| - | - | - |
| unused relative link to a plugin file | 2 to 0 | 0, as before |
| .gitmodules naming no folder | 2 to 0 | 2 to 0 |
| unused link outside, or absolute | 2 to 4 | 0, as before |
| unused submodule or LFS pointer | 2 to 4 | 2 to 4 |
| README long enough with inline code | 2 to 0 | 2 to 0 |
| README long enough only counting Japanese | 2 to 1 | 2 to 1 |
| one-language name, ordinal sign, Latin beside East Asian | 2 to 0 | 2 to 0 |

## Ids

A finding still reported keeps its id. One changes: L19 Latin beside East Asian now has the key mixed-latin. See docs/migration.md.
