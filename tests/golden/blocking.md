# submitready report for Release Notes Dummy 1.0.0

Checked 6 files in `<PLUGIN>` against the plugin directory rules read on 2026-12-31.

**Not ready: fix the 4 findings marked Validation stops or Blocks, then check again.**

Findings: Blocks 4, Warning 2, Note 1.

| Result | Rule | Where | What we found | Fix |
| - | - | - | - | - |
| Blocks | L03 Top-level bin/ folder | bin/ | claude.ai and Cowork don't install a plugin with a top-level bin/ folder | Move the files to scripts/ and call them as ${CLAUDE_PLUGIN_ROOT}/scripts/<name>. The fixed copy does the move and updates bin/ paths that start from ${CLAUDE_PLUGIN_ROOT}. |
| Blocks | L04 macOS or Windows system file | .DS_Store | this is a macOS or Windows system file | Delete the file and add it to .gitignore. The fixed copy leaves these files out. |
| Blocks | L15 README missing or too short | plugin | README missing | Add README.md to the plugin folder with at least 40 words outside code blocks. |
| Blocks | L18 Plugin name | .claude-plugin/plugin.json | Name is taken: test is reserved for Anthropic | Build the name from your own product name in lowercase letters, digits and hyphens, up to 64 characters. Don't use claude, anthropic, official, plugin, mcp or test as the whole name or as a prefix. |
| Warning | L28 File accepted only from Verified organizations | .DS_Store | 1 other file types, which may be restricted (check by hand): .DS_Store | Remove these files or move them out of the plugin folder, or ask for Verified status in the developer portal and run with --verified. |
| Warning | L30 Field from another tool's manifest | .claude-plugin/plugin.json | the directory reads icon for the listing; Claude Code ignores it | Nothing is required: the reference lists icon for the listing. One publisher reports the portal flagging the field; if yours does, delete it and keep the file at .claude-plugin/icon.png. |
| Note | L17 Listing icon | assets/icon.png | icon is at assets/icon.png; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG) | Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png (icon.jpg for a JPEG). Sources disagree on whether plugin.json should also set "icon", so decide that by hand: the fixed copy copies a square image there and leaves the field as it is. |

## Sources

- developer portal Validate report
- https://claude.com/docs/plugins/build
- https://claude.com/docs/plugins/org-sync
- https://claude.com/docs/plugins/pre-submission-checklist
- https://code.claude.com/docs/en/plugins/manifest-reference
- Disagrees with the result of L30: https://github.com/anthropics/claude-plugins-official/issues/7024

This is a local copy of the directory's checks. The portal's Validate button has the final word, and the security scan after you submit is not covered.
