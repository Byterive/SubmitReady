---
title: False positive review
summary: What was wrong before, and the comparison on fixtures and installed plugins.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# False positive review

## Fixed

| Rule | Was reported | Now |
| - | - | - |
| L19 | Japanese names in kanji and kana, halfwidth kana, long vowel and repeat marks, ordinal signs | nothing |
| L15 | a README whose words are in inline code | passes |
| L21 | the documented https bundle address | left to B06 |
| B19 | any server setting NODE_ENV and the like | npx and uv run only |
| L09 | an unused link blocked | warns |
| L29 | documented listing, theme and monitor fields warned | notes |
| B24 | (new) a printed install hint in a Python script | fixed before release |

## Comparison with the Phase 3 code (4532cf6)

Same inputs, both states of --verified: 108 fixtures and 26 installed plugin folders from the local Claude cache, read only. The comparison covered rule, result, key and exit code.

- No exit code changed on any installed plugin. That sample holds none of the cases that now exit lower: see RULE-CHANGES.md for those.
- Differences on them: L08 eol=crlf warnings, B22, B25 and L33 advisories, L29 warning to note.
- That run used the current fixtures, where the L09 and B19 failing examples were rewritten. A second run on the Phase 3 fixtures and the changed cases found the lowered exits.

This says nothing about what the portal would do with those plugins.

## Still likely to be wrong

B24 matches wording and misses rephrasing. B25 cannot see a privacy link kept on a website. L19 judges by Unicode character names. L09 may warn about a link that a script does load.
