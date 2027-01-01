---
title: Source registry
summary: Every source used by Phase 0, with its URL, check date, evidence type and how it was read.
keywords: [sources, evidence, verification, multiplatform]
status: confirmed
updated: 2027-01-01
---

# Source registry

All pages were checked on **2027-01-01**.

**Evidence types:** O official documentation; P observed in a developer portal;
C community report; B Byterive recommendation; I our inference.

**Read method:** R raw page downloaded and read or searched; S search summary
only; E carried over from earlier research and not re-read. A rule that blocks needs
an R source or a portal observation (P); see
[03-RULE-ENGINE.md](03-RULE-ENGINE.md) section 4.

Not every R page was read end to end. Long pages were searched for limits and
requirements, so a rule author rereads the cited section before coding it.

## Claude

| id | source | type | read |
|-|-|-|-|
| CL-CHECK | https://claude.com/docs/plugins/pre-submission-checklist | O | R |
| CL-PUBLISH | https://claude.com/docs/directory/publish | O | R |
| CL-SUBMIT | https://claude.com/docs/plugins/submit | O | R |
| CL-STATUS | https://claude.com/docs/directory/submission-status | O | R |
| CL-AFTER | https://claude.com/docs/connectors/building/after-publishing | O | R |
| CL-BUILD | https://claude.com/docs/plugins/build | O | R |
| CL-SURFACE | https://claude.com/docs/plugins/platform-support | O | R |
| CL-SCAN | https://claude.com/docs/plugins/scanning (organization scanning, not the directory) | O | R |
| CL-POLICY | https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy (page dated 2026-10-27) | O | R |
| CL-TERMS | https://support.claude.com/en/articles/13145338-anthropic-software-directory-terms | O | downloaded, not analysed |
| CL-MANIFEST | https://code.claude.com/docs/en/plugins/manifest-reference | O | R |
| CL-CLI | https://code.claude.com/docs/en/plugins/cli-reference | O | R |
| CL-LOCAL | `claude plugin validate --help`, Claude Code 2.1.357, run locally | O | R |
| CL-ISSUE | https://github.com/anthropics/claude-plugins-official/issues/7024 | C | E |
| CL-PORTAL | Validate reports on three Byterive plugins, 2026-12-31 | P | E |

## OpenAI

| id | source | type | read |
|-|-|-|-|
| OA-SUBMIT | https://developers.openai.com/plugins/deploy/submission | O | R |
| OA-ERRORS | https://developers.openai.com/plugins/deploy/submission-errors | O | R |
| OA-PACKAGE | https://developers.openai.com/plugins/build/plugins | O | R |
| OA-SKILLS | https://developers.openai.com/plugins/build/skills | O | R |
| OA-CLAUDE | https://developers.openai.com/plugins/guides/submit-claude-plugin | O | R |
| OA-DESKTOP | https://developers.openai.com/plugins/deploy/desktop-only | O | R |
| OA-GUIDE | https://developers.openai.com/plugins/plugin-guidelines | O | R |
| OA-SECURITY | https://developers.openai.com/plugins/guides/security-privacy | O | R |
| OA-REVIEW | https://developers.openai.com/plugins/deploy/app-review | O | downloaded, not analysed |
| OA-HELP | https://help.openai.com/en/articles/20001256-plugins-in-chatgpt | O | R |
| OA-FORUM | https://community.openai.com/t/skills-only-codex-plugin-upload-blocked-despite-approved-verification/1438173 | C | S |

## Google

| id | source | type | read |
|-|-|-|-|
| AG-BUILD | https://antigravity.google/docs/build-plugins/ | O | R |
| AG-PLUGINS | https://antigravity.google/docs/plugins/ | O | R |
| AG-MARKET | https://antigravity.google/docs/marketplace/ | O | R |
| AG-HOOKS | https://antigravity.google/docs/hooks/ | O | R |
| AG-MCP | https://antigravity.google/docs/mcp/ | O | R |
| AG-PERM | https://antigravity.google/docs/permissions/ | O | R |
| AG-MIGRATE | https://antigravity.google/docs/migration/claude-code/ | O | R |
| GC-REF | https://geminicli.com/docs/extensions/reference/ (dated 2026-11-25) | O | R |
| GC-RELEASE | https://geminicli.com/docs/extensions/releasing/ | O | R |
| GC-HOOKS | https://geminicli.com/docs/hooks/ | O | R |
| GC-MCP | https://geminicli.com/docs/tools/mcp-server/ | O | R |
| GC-POLICY | https://geminicli.com/docs/reference/policy-engine/ | O | R |
| GC-END | https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ | O | R |
| GC-WRITE | https://geminicli.com/docs/extensions/writing-extensions/ | O | R |
| GC-BEST | https://geminicli.com/docs/extensions/best-practices/ | O | R |

## Open specifications

| id | source | type | read |
|-|-|-|-|
| SPEC-SKILLS | https://agentskills.io/specification | O | R |
| SPEC-PLUGINS | https://agent-plugins.org/specification (1.1.0, Published) | O | R |
| SPEC-SCHEMA | https://agent-plugins.org/schemas/1.0.0/plugin.schema.json | O | R |
| SPEC-CLIENTS | https://agent-plugins.org/compatible-clients | O | R |

## Refresh rule (B)

Each rule records one source id and its own check date. A release re-reads every
source used by a blocking rule. A rule older than 90 days is reported as stale
in the output; it still runs.
