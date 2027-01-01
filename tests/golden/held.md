# submitready report for Release Notes Dummy 1.0.0

Checked 5 files in `<PLUGIN>` against the plugin directory rules read on 2026-12-31.

**Can be submitted, but a reviewer will read it first (1 hold).**

Findings: Held for review 1, Warning 1, Note 1.

| Result | Rule | Where | What we found | Fix |
| - | - | - | - | - |
| Held for review | L18 Plugin name | .claude-plugin/plugin.json | Name may be confused with an existing listing: test-plugin is only generic words | Build the name from your own product name in lowercase letters, digits and hyphens, up to 64 characters. Don't use claude, anthropic, official, plugin, mcp or test as the whole name or as a prefix. |
| Warning | L30 Field from another tool's manifest | .claude-plugin/plugin.json | the directory reads icon for the listing; Claude Code ignores it | No action needed: the directory reads icon for the listing, and Claude Code ignores it. |
| Note | L17 Listing icon | assets/icon.png | icon is at assets/icon.png; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG) | Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png and set "icon": "./.claude-plugin/icon.png" in plugin.json (icon.jpg for a JPEG). The fixed copy sets the field when it finds a square image. |

## Sources

- developer portal Validate report
- https://claude.com/docs/plugins/pre-submission-checklist
- https://code.claude.com/docs/en/plugins/manifest-reference

This is a local copy of the directory's checks. The portal's Validate button has the final word, and the security scan after you submit is not covered.
