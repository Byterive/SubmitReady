# submitready report for Release Notes Dummy 1.0.0

Checked 9 files in `<PLUGIN>` against the plugin directory rules read on 2026-12-31.

**Not ready: fix the 4 findings marked Validation stops or Blocks, then check again.**

Findings: Blocks 4, Held for review 1, Warning 6, Note 1.

| Result | Rule | Where | What we found | Fix |
| - | - | - | - | - |
| Blocks | B01 Command hook | hooks/hooks.json | Stop hook runs ${CLAUDE_PLUGIN_ROOT}/scripts/a.sh; the portal has refused command hooks from organizations without Verified status since about November 2026 (reported, not in the checklist) | Without Verified status, remove command hooks from hooks/hooks.json and plugin.json, and turn each one into a skill step or an opt-in script the README explains. With Verified status, run with --verified. |
| Blocks | B02 Local MCP server | .mcp.json | server local-notes runs on the user's machine; the portal has refused these from organizations without Verified status (reported, not in the checklist) | Without Verified status, use a remote server (type http, sse or ws with an https:// url) or leave the server out. With Verified status, run with --verified. |
| Blocks | L28 File accepted only from Verified organizations | scripts/a.sh | 1 scripts (start with #!): scripts/a.sh | Remove these files or move them out of the plugin folder, or ask for Verified status in the developer portal and run with --verified. |
| Blocks | L28 File accepted only from Verified organizations | server.js | 1 scripts and programs: server.js | Remove these files or move them out of the plugin folder, or ask for Verified status in the developer portal and run with --verified. |
| Held for review | B08 Scripts the validator couldn't follow | .mcp.json | .mcp.json runs server.js, which isn't a shell script | Keep the logic a hook or server runs in plain shell scripts that name each path as ${CLAUDE_PLUGIN_ROOT}/<file>, with no launchers, installs or other variables inside them. |
| Warning | B17 README doesn't name what the plugin runs | .mcp.json | README does not mention the server local-notes | Give the README one line for each script, hook, server, monitor and headersHelper: what it runs, reads, writes and sends. |
| Warning | B17 README doesn't name what the plugin runs | hooks/hooks.json | the plugin has hooks and the README does not mention them | Give the README one line for each script, hook, server, monitor and headersHelper: what it runs, reads, writes and sends. |
| Warning | B17 README doesn't name what the plugin runs | scripts/a.sh | README does not name 2 scripts: scripts/a.sh, server.js (submitready house rule) | Give the README one line for each script, hook, server, monitor and headersHelper: what it runs, reads, writes and sends. |
| Warning | B21 Text the directory policy check may flag | .mcp.json | .mcp.json holds text the check may match: variable (${CLAUDE_PLUGIN_ROOT) | Remove install steps, commands, package manager names, variables and settings file names from the plugin's text, or explain in an appeal why the plugin needs them. The check matches words. |
| Warning | B21 Text the directory policy check may flag | hooks/hooks.json | hooks/hooks.json holds text the check may match: variable (${CLAUDE_PLUGIN_ROOT) | Remove install steps, commands, package manager names, variables and settings file names from the plugin's text, or explain in an appeal why the plugin needs them. The check matches words. |
| Warning | L30 Field from another tool's manifest | .claude-plugin/plugin.json | the directory reads icon for the listing; Claude Code ignores it | Nothing is required: the reference lists icon for the listing. One publisher reports the portal flagging the field; if yours does, delete it and keep the file at .claude-plugin/icon.png. |
| Note | L17 Listing icon | assets/icon.png | icon is at assets/icon.png; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG) | Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png (icon.jpg for a JPEG). Sources disagree on whether plugin.json should also set "icon", so decide that by hand: the fixed copy copies a square image there and leaves the field as it is. |

## Sources

- developer portal Validate report
- https://claude.com/docs/plugins/pre-submission-checklist
- https://code.claude.com/docs/en/plugins/manifest-reference
- https://github.com/anthropics/claude-plugins-official/issues/7024
- submitready house rule
- Disagrees with the result of B01, B02, L28: https://claude.com/docs/plugins/pre-submission-checklist
- Disagrees with the result of L30: https://github.com/anthropics/claude-plugins-official/issues/7024

This is a local copy of the directory's checks. The portal's Validate button has the final word, and the security scan after you submit is not covered.
