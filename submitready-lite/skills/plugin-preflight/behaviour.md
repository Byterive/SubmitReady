# What the plugin runs and connects to

Read hooks, server settings, skills, commands and scripts for these.

| Check | Result |
|---|---|
| Command hooks, or local MCP servers, without Verified status (reported by plugin authors, not on the published checklist) | Blocks |
| A command path that isn't written in full from the plugin root, or uses substitutions, wildcards or inline programs | Blocks |
| A command that reaches above the plugin folder | Blocks |
| MCP settings that can't be read, or a remote server address that isn't secure | Blocks |
| A package launcher without an exact version | Blocks |
| Installing or cloning code in a way the directory can't check | Will be refused |
| A dependency install from a lockfile | Held for review |
| A settings file that changes where packages come from | Held, or Blocks beside a launcher |
| A server given as a bundle file, started through a shell or a package script, or a script that runs other code | Held for review |
| A real key, token or password in any file | Blocks |
| A credential read from the user's machine and sent or passed to a server | Held, Blocks for a web hook |
| A hooks file that isn't valid, or a web hook without a secure address | Blocks |
| A server setting that changes the search path or how packages run | Warning |
| Skills that pre-approve more than reading tools, beside a dependency install | Blocks |
| Network use the README doesn't mention | Warning |
| A script, hook or server the README doesn't name | Warning |

## Known gap

The portal can report that a plugin may use a credential from the user's machine when nothing visible explains it. What triggers it is not known. Always list it under Not checked.
