---
title: Platform research
summary: Official requirements for Claude, OpenAI, Antigravity and Gemini CLI, with conflicts, observed behaviour and unknowns kept apart.
keywords: [research, claude, openai, antigravity, gemini, requirements]
status: confirmed
updated: 2027-01-01
---

# Platform research

Checked 2027-01-01. Source ids are in [09-SOURCE-REGISTRY.md](09-SOURCE-REGISTRY.md).
Statements are official documentation unless marked **Observed** (portal),
**Community**, **Recommendation** or **Inference**.

## 1. Claude Code and the Claude plugin directory

| topic | requirement | source |
|-|-|-|
| Manifest | `.claude-plugin/plugin.json`; `name` is the only key Claude Code requires; the directory also wants `description`, `author`, `version` (warning) | CL-MANIFEST, CL-CHECK |
| Name | lowercase, digits, hyphens, up to 64; reserved words refused | CL-CHECK |
| Layout | `skills/<name>/SKILL.md`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`; a top-level `bin/` can't be installed in chat or Cowork | CL-SURFACE |
| Surfaces | chat, Cowork and Claude Code load different component subsets | CL-SURFACE |
| Files | non-image, non-font files under 256 KiB; 512 files or fewer; every file under 5 MiB; binaries held | CL-CHECK |
| Execution | package launchers must be pinned; running registry packages needs Verified status; detailed lockfile rules | CL-CHECK |
| MCP | remote: `http`, `sse` or `ws` with `https` or `wss`; local servers load in Cowork and Claude Code, ignored in chat | CL-CHECK, CL-SURFACE |
| Listing | README of 40 words or more, and a licence; icon and listing URLs read from the manifest | CL-CHECK, CL-MANIFEST |
| Policy | privacy policy when data is collected or a remote service used; support contact; documentation; three example prompts; no hidden instructions; no fetching behaviour instructions at run time | CL-POLICY |
| Eligibility | paid plan; on Team and Enterprise an Owner or a role with Directory permission | CL-PUBLISH |
| Verification | Verified status is requested in the portal, needs a proven domain, decided by a person | CL-PUBLISH |
| Submission | from a GitHub repository; may be private while validating, public before publishing; 10 submissions per 24 hours | CL-SUBMIT |
| Review | Validate, then scan and security scan on every commit; results block, refuse, hold, warn or note; a failed first scan rejects; one appeal per decision | CL-CHECK, CL-SUBMIT |
| Updates | push to the tracked branch or tag; raise `version` | CL-AFTER |
| Validator | `claude plugin validate`, with `--strict`, `--json`, and from 2.1.305 `--profile directory`, which runs a subset of directory checks | CL-CLI, CL-LOCAL |

### Conflicts and observed behaviour

| item | detail | effect |
|-|-|-|
| CONFLICT: local MCP servers | CL-PUBLISH says to distribute a local server inside a plugin bundle and names no status condition. Community reports (CL-ISSUE) say the portal refused them without Verified status. Rule B02 follows the reports. | Decision Q50 |
| CONFLICT: images named in code | CL-CHECK says held. **Observed:** refused without Verified status. Rule L24 follows the portal. | keep, cite both |
| CONFLICT: links | CL-CHECK blocks a link only where the plugin loads it, warns elsewhere. Rule L09 blocks all. | Phase 3 |
| Restricted files | **Observed:** scripts, package files and others blocked without Verified status. Not in CL-CHECK. Rule L28. | label as portal |
| Policy G | CL-POLICY says software must not query or extract data from user-uploaded files. How it applies to a tool whose job is reading the user's own plugin folder is UNKNOWN. | risk R3 |
| Credential finding | **Observed** "may use a credential from the user's machine" with an unknown trigger. | not checked |

## 2. OpenAI: ChatGPT and Codex plugin directory

One directory serves both (OA-PACKAGE). Input is a ZIP.

| topic | requirement | source |
|-|-|-|
| Manifest | root `plugin.json` (Agent Plugins schema) or `.codex-plugin/plugin.json`; `.claude-plugin/plugin.json` is converted on a skills-only upload | OA-ERRORS, OA-CLAUDE |
| Package name | up to 64; ASCII letters, digits, `_`, `-`; starts with a letter or digit | OA-ERRORS |
| Version, description, author | semantic version up to 64; manifest `description` up to 1,024; `author.name` up to 120 | OA-ERRORS |
| Listing, upload check | display name 80, short description 240, developer name 120 | OA-ERRORS |
| Listing, final submission | display name 30, short description 30, long description 4,000, developer name 80, fixed category list, up to 20 capabilities of 120, up to 3 unique prompts of 128 | OA-ERRORS |
| Skills | immediate children of `skills/`; valid YAML front matter; `name`; `description` up to 1,024; non-empty body; `plugin:skill` up to 64 | OA-ERRORS |
| Archive | 100 MB compressed, 512 MiB extracted, 5,000 entries, 100 MiB per entry, 20 path segments, no links, no case or Unicode collisions, exactly one plugin root | OA-ERRORS |
| Icons | `logo` and `composerIcon`, square, 48 px or more, raster up to 4,096 px, 5 MiB each, PNG, JPEG, WebP or SVG | OA-SUBMIT |
| Hooks and apps | packages with lifecycle hooks or app references can't be submitted to the public directory | OA-SUBMIT |
| Claude-only parts | commands and agents become skills; `userConfig` unsupported; provider-neutral wording | OA-CLAUDE |
| MCP | public submission wants a public `https` server, domain verification, tool annotations, 5 positive and 3 negative test cases, demo recording; no API keys or fixed headers; one connected server; none can be added later to a skills-only plugin | OA-SUBMIT |
| Local execution | local MCP needs approved-partner allowlisting; skills needing desktop set `requires_local_executor`; contact a partner if the core needs local files | OA-DESKTOP, OA-CLAUDE |
| Identity | verified individual or business; organization owner or Apps Management write | OA-SUBMIT, OA-GUIDE |
| Privacy and conduct | published privacy policy; support contact; suitable for ages 13 and up; no ads; commerce limited to physical goods | OA-GUIDE |
| Review | automated checks and skill safety scans, then review; appeal by replying to the email; you publish after approval | OA-SUBMIT |
| Updates | new ZIP with new version and review; MCP tools rescanned daily | OA-SUBMIT |
| Local distribution | repo marketplace at `.agents/plugins/marketplace.json`; Codex also reads `.claude-plugin/marketplace.json` | OA-PACKAGE |
| Validator | no local validator appears in the pages read: UNKNOWN | |

**CONFLICT: eligibility.** OA-HELP says "Public submission of plugins that
contain only skills is limited to selected publishers" and that verification
does not make everyone eligible. OA-SUBMIT and OA-CLAUDE describe a skills-only
upload and do not mention the limit. **Community** posts report being blocked
(OA-FORUM). A local check can't decide this; report it as a manual gate.

**Superseded:** the earlier report read 1,024 and 4,000 as two limits on one
field. They are two fields: manifest `description` and listing long description.

## 3. Google Antigravity

| topic | requirement | source |
|-|-|-|
| Manifest | `plugin.json` at the root, or `.antigravity-plugin/plugin.json`, which wins; published schema, closed, `name` required | AG-BUILD |
| Name | lowercase kebab-case | AG-BUILD |
| Branding | don't start `displayName` or name with Antigravity, Gemini, Claude or Cursor | AG-BUILD |
| Layout | `skills/`, `agents/`, `rules/`, `hooks.json`, `mcp_config.json`, `sidecars/`, `themes/`, `scripts/`; `commands/` and `.mcp.json` are ignored with a warning | AG-BUILD |
| Skills | `name` 1 to 64 matching the folder; `description` 1 to 1,024 | AG-BUILD |
| Hooks | root `hooks.json`, named groups; command hooks only; run through `sh` or `cmd.exe`; non-zero exit is ignored (fails open) | AG-BUILD, AG-HOOKS |
| MCP | `mcp_config.json`; remote `serverUrl` over Streamable HTTP; legacy SSE not supported; secrets asked through `variables` | AG-MCP, AG-BUILD |
| Permissions | deny, then ask, then allow; terminal sandbox without network by default where available | AG-PERM |
| Agent Plugins | packages declaring an agent-plugins.org `$schema` load under that spec; unsupported versions are rejected | AG-BUILD |
| Marketplace | curated; needs `name`, `displayName`, `description`, `version`, `logo`, `suggestedPrompts`, `author`, README; partner intake form | AG-BUILD |
| Logo | square, 128 px or more, SVG, PNG, JPEG or WebP | AG-BUILD |
| Install | `agy plugin install` from GitHub URL or folder, no listing needed | AG-PLUGINS |
| Updates | raise `version` on every release so installed clients detect updates | AG-BUILD |
| Validator | `agy plugin validate`, `--strict`, `--json`; errors always fail, warnings only under `--strict` | AG-BUILD |
| Import | `agy plugin import claude` converts manifest, skills, commands | AG-MIGRATE |

UNKNOWN: review time, fee, eligibility, rejection and appeal process,
developer verification, privacy requirements, size and file-count limits, and
whether `agy plugin validate` runs any plugin code.

## 4. Gemini CLI (legacy)

Consumer plans (free, Pro, Ultra) stopped being served on 2026-06-18;
enterprise licences and paid API keys continue (GC-END).

| topic | requirement | source |
|-|-|-|
| Manifest | `gemini-extension.json` in the root: name (lowercase, dashes, expected to match the folder), version, description, `mcpServers`, `contextFileName`, `excludeTools`, `settings` | GC-REF |
| Layout | `commands/*.toml`, `skills/`, `hooks/hooks.json`, `agents/` (preview), `policies/*.toml` | GC-REF |
| Variables | `${extensionPath}`, `${workspacePath}` | GC-REF |
| Permissions | extension policies can't allow tools or enable yolo mode; install and updates ask for consent | GC-REF |
| Secrets | `settings` with `sensitive` go to the keychain; the shell environment is filtered | GC-REF |
| Listing | public repository, topic `gemini-cli-extension`, manifest in the root; crawled daily, no review described | GC-RELEASE |
| Updates | git commits or GitHub releases | GC-RELEASE |

UNKNOWN: a local validate command (none found in the reference, release,
writing or best-practices pages), icon rules, privacy rules, and whether the
gallery still accepts new entries.

## 5. Shared specifications

- **Agent Skills:** `name` 1 to 64, lowercase, digits, hyphens, no leading,
  trailing or double hyphen, matches the folder; `description` 1 to 1,024.
- **Agent Plugins 1.1.0:** root `plugin.json` with required `$schema` and `name`;
  closed schema; `skills/`, `mcp.json`, `hooks.json`; icon at `assets/icon.png`;
  vendor data under `extensions`; paths stay inside the root.
- Listed clients include ChatGPT and Codex. Claude Code is not on that list.
- The 1.0.0 and 1.1.0 manifests differ; a validator picks rules by `$schema`.

## 6. Review-process summary

| platform | pre-check | review | rejection path |
|-|-|-|-|
| Claude | portal Validate | scan, security scan, holds to a person | in-portal appeal |
| OpenAI | upload checks | skill scans and review | reply to email |
| Antigravity | `agy plugin validate` | curated selection | UNKNOWN |
| Gemini CLI | gallery validation | none described | UNKNOWN |

No local result predicts approval on any of them.
