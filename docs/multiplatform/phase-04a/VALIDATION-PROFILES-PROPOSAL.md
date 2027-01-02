---
title: Proposal: validation profiles
summary: Standard, Strict and Documented-only. Not built.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Proposal: validation profiles

Not implemented. A profile decides **which findings count towards the verdict**. `--strict-freshness` decides **whether old sources stop a pass**. They are separate and can be combined.

## Profiles

| Profile | Counts towards the exit code | For |
| - | - | - |
| standard (default) | today's behaviour: blocks 2, holds 1, incomplete 4 | normal use |
| strict | as standard, and every warning counts as a hold | CI that wants nothing open |
| documented-only | only findings with an official source that does not disagree | asking "what do the published pages say?" |

No profile hides a finding. One that does not count is still listed and marked "not counted", with their number in the verdict. Incomplete checks count in every profile.

## Backward compatibility

The default is unchanged. One option, `--profile`, and `profile=` in the API. The JSON report gains `profile` and, per finding, `counted`: schema 1.2. The summary counts and `verdict` text must say which profile ran.

## Risks

- **documented-only can pass a plugin the portal refuses.** B01 and B02 rest on community reports and would not count. The verdict must say so.
- It would also stop counting the house holds L31 (environment files) and L32 (broken configuration). I recommend that L31 counts in every profile, because the risk there is a leaked secret. (superseded 2027-01-02, Q67: L31 and L32 both count in every profile.)
- strict will fail most real plugins: B21 and L30 warn widely.
- Three profiles multiply the test cases for verdicts and exit codes.

## Effort and phase

Small to medium: the exit code and verdict in core, the report formats, CLI, API, schema and tests. Recommended after Phase 4B, when the probes have settled B01 and B02, and before the platform adapters (Phase 5) so that each adapter gets it.
