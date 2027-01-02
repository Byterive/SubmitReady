---
title: Proposal: distribution artifacts
summary: Separate packages for development, CLI, portable use and each plugin platform. Not built.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Proposal: distribution artifacts

Not implemented.

## Why

The repository root is the plugin, so development files ship with it. Tracked files: 1181 KiB, of which docs/multiplatform is 647 KiB and tests 248 KiB. Without docs/multiplatform it is 533 KiB, above the 500 KiB the portal report allows publishers without Verified status (SubmitReady needs Verified for its scripts anyway).

## Artifacts

| Artifact | Contents | State today |
| - | - | - |
| Development | everything, with history | the branch |
| CLI wheel and sdist | submitready/ | wheel built and install-tested |
| Portable | submitready.pyz | scripts/build_pyz.py |
| Claude plugin | manifest, skill, scripts/preflight.py, submitready/, README, licence, privacy, changelog, icon, docs/*.md; about 285 KiB | the repository root |
| OpenAI, Antigravity, Gemini | each a thin skill or manifest around the same engine | none; needs the adapters |

## How

One script, scripts/build_dist.py, with an explicit include list for each target. It writes a new folder, then the self-check and a smoke test run on that folder. A test fails when a new tracked file is in no list and not marked development-only.

The directory reads a plugin from a Git repository, so the Claude artifact has to be committed somewhere:

| Option | For | Against |
| - | - | - |
| a) release branch written by CI (recommended) | one repository, nothing moves | the portal path must point at that branch; not checked that it can (superseded 2027-01-02: the portal has a Branch or tag field, see ../phase-04b/PORTAL-EVIDENCE.md; Q66 a chosen) |
| b) plugin in a subfolder | no generated branch | moves files, or keeps two copies of the engine |
| c) separate distribution repository | clean history | a second repository to maintain |

## Risks

A file left off a list breaks only the artifact: the smoke test has to run from it. Saved finding ids are unaffected. Effort: small for the Claude and portable artifacts (one script and one test file), medium for release automation; each platform artifact belongs to that platform's phase.

## Phase

Claude artifact before the next portal submission; the rest in Phase 11 with CI, released in Phase 12.
