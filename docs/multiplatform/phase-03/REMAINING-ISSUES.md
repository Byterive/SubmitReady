# Remaining issues

## Evidence

- B01 and B02 rest on community reports, confidence low, until the probe plugins are run through Validate (VALIDATE-DUMMIES.md in phase-02).
- The portal report behind L24, L28, B21 and part of L17, L29 and L30 is one run from 2026-12-31. It falls due 2027-01-30.
- The policy checklist falls due 2027-02-01. A CI job with `--strict-freshness` returns 4 from 2027-01-31.
- The MCP documentation that the checklist points to for B05 was not read.
- Confidence values are one reviewer's judgement.
- Until Phase 4, B01 passes hooks that are not commands, against what publishers report.

## Code

- rules/layout.py (661 lines) and rules/behaviour.py (660) are over the 400-line budget. Splitting them needs your approval.
- A finding's id moves when its key's subject changes: a hook command edited, a server renamed.
- Findings that share rule, path and key are numbered in order, so removing the first renumbers the rest.
- `rules list` has no text form of the new metadata; use `--format json`.
- The evidence registry is in the code, so updating a date needs a new release.

## Repository

- Text in the repository is about 880 KiB against the directory's 500 KiB limit for publishers without Verified status, mostly documents. Q59 a (leave docs/multiplatform out of main) applies at merge; CLI-REFERENCE.md and JSON-CONTRACT.md are user documents that would also be left out.
- The Phase 2 reference documents describe schema 1.0. MIGRATION-GUIDE.md states what changed.
