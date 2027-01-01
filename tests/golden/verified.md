# submitready report for Release Notes Dummy 1.0.0

Checked 7 files in `<PLUGIN>` against the plugin directory rules read on 2026-12-31.

**Ready to validate in the portal: nothing blocks or holds.**

Findings: Warning 1, Note 2.

| Result | Rule | Where | What we found | Fix |
| - | - | - | - | - |
| Warning | L30 Field from another tool's manifest | .claude-plugin/plugin.json | the directory reads icon for the listing; Claude Code ignores it | No action needed: the directory reads icon for the listing, and Claude Code ignores it. |
| Note | B01 Command hook | hooks/hooks.json | Stop hook runs ${CLAUDE_PLUGIN_ROOT}/scripts/a.sh; allowed for Verified organizations | Without Verified status, remove command hooks from hooks/hooks.json and plugin.json, and turn each one into a skill step or an opt-in script the README explains. With Verified status, run with --verified. |
| Note | L17 Listing icon | assets/icon.png | icon is at assets/icon.png; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG) | Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png and set "icon": "./.claude-plugin/icon.png" in plugin.json (icon.jpg for a JPEG). The fixed copy sets the field when it finds a square image. |

## Sources

- developer portal Validate report
- https://code.claude.com/docs/en/plugins/manifest-reference
- https://github.com/anthropics/claude-plugins-official/issues/7024

This is a local copy of the directory's checks. The portal's Validate button has the final word, and the security scan after you submit is not covered.
