---
title: Risks, decisions and outstanding research
summary: Project risks, the open decisions with options and recommendations, and what is still unknown.
keywords: [risks, decisions, questions, research]
status: draft
updated: 2027-01-01
---

# Risks, decisions and outstanding research

## 1. Risks

| id | risk | impact | mitigation |
|-|-|-|-|
| R1 | platforms change or don't publish their checks | wrong "ready" | per-rule dates, stale notice, compare with portals |
| R2 | OpenAI limits skills-only listings to selected publishers | a passing package can't be listed | manual gate on every report |
| R3 | Claude policy G (user-uploaded files) and OpenAI's local-files route may apply to SubmitReady itself | listing refused | ask before investing in a listing |
| R4 | the repo root is the shipped Claude plugin | new files, docs and other manifests ship in it and can trip portal word or file checks | keep foreign manifests out; decide Q43, Q51 |
| R5 | adding platforms breaks Claude behaviour | regression | golden tests first |
| R6 | Gemini CLI is winding down for consumers | wasted work | legacy, basic checks |
| R7 | no Antigravity, Gemini or Codex tool installed, no OpenAI validator found in the pages read | rules unverified against reality | label confidence; compare when possible |
| R8 | macOS never run; Phase 1 not run in CI because nothing is pushed (an earlier line said CI had not run at all: wrong) | platform bugs | local Windows and Linux runs; CI on the next approved push |
| R9 | a checker that reads hostile input | crash or leak | security tests, masking, no execution |
| R10 | portal word matching flags a validator's own text | SubmitReady refused | keep pull request #12's check; appeal |

## 2. Decisions needed

Numbers continue the project's question list. Each needs its own answer.

**Answered on 2027-01-01** (the questions below are kept as asked): Q43 D, Q44 A,
Q45 A, Q46 A, Q47 A, Q48 A, Q49 A, Q50 C, Q51 A, Q52 A, Q53 C, Q54 B.

**Q43. How should SubmitReady itself be packaged for other platforms?**
A) Keep this repo as the Claude plugin; later generate other packages into an
untracked folder and publish them from their own repositories. B) All manifests
side by side in the root. C) Restructure into one folder per platform (moves
files, changes the Claude submission path). D) Command line only for now.
**Recommend D**, then A: the brief asks for validation, not new listings.

**Q44. Which new target first?**
A) OpenAI, then Antigravity, then Gemini CLI. B) Antigravity first.
C) OpenAI and Antigravity in one phase. D) OpenAI only.
**Recommend A:** OpenAI documents the most checks and no local validator was found in the pages read.

**Q45. Exit code when a check errors or can't run?**
A) New code 4 on every target. B) Count it as a hold (1). C) Keep codes, change
only the verdict text. D) Code 4 on new targets only.
**Recommend A:** today Claude runs can say ready when a check never ran.

**Q46. Target when `--target` is omitted?**
A) Always Claude. B) Detect, stop if ambiguous. C) Detect, fall back to Claude.
D) Require `--target`.
**Recommend A:** nothing existing changes.

**Q47. Native validators?**
A) Opt-in `--native`. B) Run whenever installed. C) Never run; print the
command. D) Opt-in, documented for developers only.
**Recommend A.**

**Q48. Gemini CLI depth?**
A) Basic manifest and layout checks, labelled legacy. B) Full profile.
C) Defer. D) Drop (narrows the brief).
**Recommend A.**

**Q49. When to close the Claude checklist gaps?**
A) Before new platforms. B) After OpenAI. C) At the end. D) Not in this work.
**Recommend A:** it protects the platform already in use.

**Q50. Rule B02 (local server blocks) against Anthropic's publish page?**
A) Downgrade to hold and cite both. B) Keep as block. C) Keep until a dummy
plugin is run through Validate, then decide. D) Remove.
**Recommend C.**

**Q53. Rule B01 (command hooks block) rests on a community report.**
A) Downgrade to hold. B) Keep as block. C) Keep until a dummy plugin is run
through Validate, then decide. D) Remove.
**Recommend C:** Anthropic's checklist describes hook commands and no ban was
found in it.

**Q54. Severity when a `.env` file is flagged by name (never opened)?**
A) Warning. B) Hold. C) Block. D) Note.
**Recommend B:** it may hold secrets that the checker will not read.

**Q51. The Phase 0 branch?**
A) Keep local until reviewed. B) Push the branch. C) Push and open a draft pull
request. D) Move these documents out of the shipped plugin before any push.
**Recommend A:** pushing publishes them.

**Q52. Confirm these are out of scope** (not named in the brief): Gemini
consumer app skills, Gemini Enterprise, Google Connected Apps, and checking
self-hosted marketplace files.
A) All out. B) Add marketplace file checks. C) Add Gemini app skills. D) Add
both.
**Recommend A.**

## 3. Already decided by the brief

Targets (earlier question Q40): Claude, OpenAI, Antigravity and Gemini CLI as
legacy. This replaces the earlier recommendation of two targets.

Still open from before: Q36 (merge pull request #12), Q37 to Q39 (ask OpenAI,
Antigravity package, Marketplace), Q41 (Lite's checklists), Q42 (rules B18 to
B20). Q43 does not answer Q38.

## 4. Outstanding research

| item | how to close |
|-|-|
| OpenAI skills-only eligibility and the local-files route | ask OpenAI (Q37) |
| What triggers the Claude credential finding | ask Anthropic |
| Whether Claude refuses local servers without Verified status | portal Validate (Q50) |
| Antigravity review process, limits, privacy rules | intake form, Google |
| Whether `agy plugin validate` runs code or uses the network | install in a disposable environment and observe |
| Gemini CLI gallery state and any validate command | gallery and CLI help |
| Claude directory terms and OpenAI remote-server review | read in full before Phase 4 and any MCP rules |
| Agent Plugins 1.1.0 schema files | download before Phases 6 and 7 |
