# Manifest and listing

| Check | Result |
|---|---|
| plugin.json missing or not valid JSON | Blocks |
| Name not lowercase letters, digits and hyphens, up to 64 characters; or a reserved word such as claude, anthropic, official, plugin, mcp or test | Blocks |
| A name made only of generic words | Held for review |
| Look-alike or invisible characters in the display name or author | Blocks |
| A component key misspelled, or placed inside the experimental object | Blocks |
| A component path that climbs out of the plugin | Blocks |
| Wrong capitals in component folder or file names | Blocks |
| Front matter in a skill, command or agent that can't be read, or a description that isn't text | Blocks |
| description, author or version not set | Warning |
| A listing link that isn't https | Warning |
| The hooks file also named in plugin.json | Warning |
| A field Claude Code doesn't know; listing-only fields such as the support and privacy links are reported too | Warning |
| An icon field (the directory reads it, Claude Code ignores it) | Warning |

## Icon

The directory picks up a square PNG named icon inside the .claude-plugin folder, with no icon field needed. Note an icon kept anywhere else. Warn when there is no icon at all, or it isn't square.

## Not checkable by reading

Whether the name is already taken or looks like another brand or publisher.
