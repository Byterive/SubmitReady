---
title: Phase 4A implementation report
summary: What was built, the judgement calls and the requirement trace.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Phase 4A implementation report

Rule set 2027.01.02.1, schema 1.1 (unchanged). 59 rules (was 53). B01 and B02 report exactly what they did before.

## Commits

| Commit | What |
| - | - |
| 6781cdf | Pure split of layout.py and behaviour.py; frozen schema 1.1. All 410 tests passed unchanged, rule-set digest unchanged. |
| c0591de | Rule changes and six provisional advisories. |
| 310d14c | Piped-download advisory reads scripts the way the package rules do (a false positive found on a real plugin). |
| 869f9dc | User documents outside docs/multiplatform, page generator. |
| 07ca173 | Six gaps found in review: L09 fixed copy, absolute links and .gitmodules; L21 limited to bundle addresses; L33 unreadable and named hook files; L19 fullwidth. |

## Judgement calls to check

1. **L09 exits 4 for content it did not see.** A link pointing outside the plugin's own files, a submodule or an LFS pointer that nothing loads is a warning, and the check is marked not_checked. A link with a relative target to a file of the plugin only warns; an absolute target never counts as inside. The fixed copy leaves links and submodules out, so that status is not carried over to it.
2. **"Loaded" is SubmitReady's definition:** component folders and default files, README and licence, paths plugin.json names, and paths read through CLAUDE_PLUGIN_ROOT. A file a running script imports by itself is not followed.
3. **L15 holds, not blocks,** a short README that is long enough once Japanese or Chinese characters are counted (two per word). The directory's method is unknown.
4. **L19 warns** on Latin beside Japanese, Chinese or Korean, where the checklist says one writing system.
5. **B05 still blocks streamable-http.** Claude Code accepts it; the checklist lists only http, sse and ws.
6. **B10 without Verified status** keeps its result, now marked inferred.
7. **L17:** no code path ever added an icon field. What was suspended is the fixed copy repointing an existing one; the fix text no longer says to set it.
8. **L14 unchanged.** No source supports allowing .ico.
9. **L29 listing fields are now notes** (they were warnings), so that following B25's advice does not raise a warning.

## Split

layout.py (L01-L14), manifest.py (L15-L23), components.py (L24-L27), behaviour.py (B01-B08), packages.py (B09-B12), disclosure.py (B13-B17), advisory.py (new), readers.py and common.py (shared). The old names still import from layout and behaviour.

## Requirement trace

| Requirement | Status | Evidence |
| - | - | - |
| B01/B02 unchanged, hook types distinguished | Done | readers.hook_type; HookTypeTest; comparison run shows no B01/B02 difference |
| Mods and workflows advisories | Done | L33, L34 |
| B20 scope, unconfirmed apart | Done | B20, B22; PackageTest |
| L09 | Done, with calls 1 and 2 | LinkTest |
| B19 | Done | test_B19_only_npx_and_uv_run |
| L19 | Done, with call 4 | NamesTest |
| L15 | Done, with call 3 | ReadmeTest |
| L08 | Done | AttributeTest; newer lines are not auto-removed |
| B10 | Done | test_B10_is_inferred_without_verified_status |
| B11, L28 conflicts kept | Done (already so) | ConflictTest |
| L17 | Done, see call 7 | IconFieldTest |
| Privacy, runtime fetch, monitors | Done | B23, B24, B25 |
| L14 | Done: no change | EVIDENCE-REVIEW.md |
| L21 | Done | ManifestPathTest |
| L29 | Done | ManifestPathTest |
| MCP documentation for B05 | Partial | type, url and reserved-name passages read; the long page was searched, not read whole |
| Split | Done | 6781cdf |
| CLI and JSON docs at 1.1, user docs apart | Done | docs/; UserDocumentTest |
| Generation tested without committed copies | Done | scripts/gen_docs.py, tests/test_docs.py; suite passes with docs/multiplatform deleted |
| Tests, coverage, CI | See TEST-RESULTS.md | No test removed. Coverage was not measured with a coverage tool |
| Proposals | Done | DISTRIBUTION-PROPOSAL.md, VALIDATION-PROFILES-PROPOSAL.md |
| Push, no merge or publish, stop | See TEST-RESULTS.md | |

## Rollback

`git revert` of the Phase 4A commits in reverse order returns the rule set to 2027.01.02. Callers who saved ids of new rules lose them.
