# submitready report for Release Notes Dummy 1.0.0

Checked 5 files in `<PLUGIN>` against the plugin directory rules read on 2026-12-31.

**Ready to validate in the portal: nothing blocks or holds.**

Findings: Warning 1, Note 1.

| Result | Rule | Where | What we found | Fix |
| - | - | - | - | - |
| Warning | L30 Field from another tool's manifest | .claude-plugin/plugin.json | the directory reads icon for the listing; Claude Code ignores it | Nothing is required: the reference lists icon for the listing. One publisher reports the portal flagging the field; if yours does, delete it and keep the file at .claude-plugin/icon.png. |
| Note | L17 Listing icon | assets/icon.png | icon is at assets/icon.png; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG) | Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png (icon.jpg for a JPEG). Sources disagree on whether plugin.json should also set "icon", so decide that by hand: the fixed copy copies a square image there and leaves the field as it is. |

## Sources

- developer portal Validate report
- https://code.claude.com/docs/en/plugins/manifest-reference
- Disagrees with the result of L30: https://github.com/anthropics/claude-plugins-official/issues/7024

This is a local copy of the directory's checks. The portal's Validate button has the final word, and the security scan after you submit is not covered.
