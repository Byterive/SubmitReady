---
title: Compatibility matrix
summary: How each plugin part and rule maps across Claude, OpenAI, Antigravity and Gemini CLI, and what a single source must change.
keywords: [compatibility, matrix, conversion, platforms]
status: confirmed
updated: 2027-01-01
---

# Compatibility matrix

From official documentation checked 2027-01-01
([01-PLATFORM-RESEARCH.md](01-PLATFORM-RESEARCH.md)). UNKNOWN means no
statement was found, not that anything is allowed.

## 1. Parts

| part | Claude | OpenAI | Antigravity | Gemini CLI |
|-|-|-|-|-|
| manifest | `.claude-plugin/plugin.json` | root `plugin.json` or `.codex-plugin/plugin.json` | `plugin.json` or `.antigravity-plugin/plugin.json` | `gemini-extension.json` |
| skills | yes | yes | yes | yes |
| commands | Markdown | convert to skills | ignored (import converts) | TOML |
| agents | Markdown | convert to skills | Markdown | Markdown, preview |
| rules or context | none in plugins | none documented | `rules/` | context file |
| hooks file | `hooks/hooks.json` | same path; blocks public listing | `hooks.json` | `hooks/hooks.json` |
| MCP file | `.mcp.json` | `mcp.json` or `.mcp.json` | `mcp_config.json` or `mcp.json` | in the manifest |
| local MCP | Cowork and Claude Code | approved partners | supported | supported |
| user values | `userConfig` | none; use inputs or OAuth | `variables` per server | `settings` |
| root variable | `CLAUDE_PLUGIN_ROOT` | `PLUGIN_ROOT` (Claude name also set for hooks) | `PLUGIN_ROOT` | `extensionPath` |
| icon | manifest `icon` | `logo` and `composerIcon`, 48 px up | `logo`, 128 px up | UNKNOWN |

## 2. Names

| rule | Claude | OpenAI | Antigravity | Gemini CLI |
|-|-|-|-|-|
| characters | a-z 0-9 - | letters, digits, _ - | a-z 0-9 - | lowercase, digits, - |
| max length | 64 | 64 | UNKNOWN (skills 64) | UNKNOWN |
| banned | claude, anthropic and others | UNKNOWN | prefixes of four product names | UNKNOWN |

Portable choice (recommendation): lowercase kebab-case, 64 or fewer, no double
hyphen, no vendor name.

## 3. Distribution

| | Claude | OpenAI | Antigravity | Gemini CLI |
|-|-|-|-|-|
| open install | own marketplace | repo marketplace | GitHub URL | git URL |
| public listing | directory, reviewed | directory, reviewed; skills-only limited | curated marketplace | crawled gallery |
| input | GitHub repository | ZIP | intake form | public repository |
| update | push to tracked ref | new ZIP | raise `version` | git or releases |
| identity | plan and role | verified individual or business | UNKNOWN | GitHub account |
| local validator | yes | UNKNOWN | yes | UNKNOWN |

## 4. What a Claude plugin needs elsewhere

| if it has | OpenAI | Antigravity | Gemini CLI |
|-|-|-|-|
| only skills | works as a skills-only upload; publisher gate | needs `plugin.json` or import | needs manifest |
| commands | convert | convert | rewrite as TOML |
| command hooks | remove for public listing | rewrite format | rewrite events and variables |
| `.mcp.json` | remote URL for public use | rename and reshape | move into manifest |
| `userConfig` | replace | `variables` | `settings` |
| `bin/` or scripts | local-execution question | allowed | allowed |
| "Claude" wording | neutralise | branding rule on names | none documented |

## 5. Matrix verdicts for `--compatibility`

| verdict | meaning |
|-|-|
| ready | manifest for that platform exists and no blocking finding |
| blocked | manifest exists, blocking findings |
| needs conversion | no manifest for it; list what would have to change |
| can't tell | incomplete checks or ambiguous detection |

"ready" is never "will be approved"; manual gates are printed beside it.
