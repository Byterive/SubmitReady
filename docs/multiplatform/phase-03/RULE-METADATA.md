# Rule metadata

Generated from `submitready rules list --format json`, ruleset 2027.01.02. Edit submitready/rules/catalogue.py, not this page.

53 rules. Confidence: high 26, medium 22, low 5, unknown 0. First evidence: official 44, portal_observed 5, community 2, byterive_recommendation 2.

Every rule applies to platform `claude` and manifest version `any` (a Claude plugin.json carries no schema version). Publisher level is `all` except L28 (`not_verified`). Test references are `test_rule_examples.RuleExamples.test_<id>_passes` and `_fails`.

| ID | Result | Category | Confidence | Evidence (source: type) | Verified | Automatic fix | Action |
| - | - | - | - | - | - | - | - |
| B01 | Blocks | hooks | low | CL-ISSUE-7024: community, CL-CHECK: official | 2027-01-02 | no | remove |
| B02 | Blocks | mcp | low | CL-ISSUE-7024: community, CL-CHECK: official | 2027-01-02 | no | replace |
| B03 | Blocks | hooks | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B04 | Blocks | hooks | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B05 | Blocks | mcp | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B06 | Held for review | mcp | high | CL-CHECK: official | 2027-01-02 | no | replace |
| B07 | Held for review | mcp | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B08 | Held for review | hooks | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B09 | Blocks | packages | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B10 | Will be refused | packages | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B11 | Held for review | packages | medium | CL-CHECK: official, CL-ISSUE-7024: community | 2027-01-02 | no | review |
| B12 | Held for review | packages | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B13 | Blocks | credentials | medium | CL-CHECK: official | 2027-01-02 | no | remove |
| B14 | Held for review | credentials | medium | CL-CHECK: official | 2027-01-02 | no | review |
| B15 | Warning | disclosure | low | CL-CHECK: official | 2027-01-02 | no | edit |
| B16 | Held for review | files | medium | CL-CHECK: official | 2027-01-02 | no | replace |
| B17 | Warning | disclosure | low | CL-CHECK: official | 2027-01-02 | no | edit |
| B18 | Blocks | hooks | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B19 | Warning | mcp | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| B20 | Blocks | packages | high | CL-CHECK: official | 2027-01-02 | no | edit |
| B21 | Warning | policy | low | BR-PORTAL: portal_observed | 2026-12-31 | no | edit |
| L01 | Blocks | layout | high | CL-CHECK: official | 2027-01-02 | no | add |
| L02 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L03 | Blocks | layout | medium | CL-BUILD: official, CL-ORGSYNC: official | 2027-01-02 | conditional | move |
| L04 | Blocks | files | high | CL-CHECK: official | 2027-01-02 | yes | remove |
| L05 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L06 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L07 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | no | move |
| L08 | Validation stops | layout | high | CL-CHECK: official | 2027-01-02 | conditional | edit |
| L09 | Blocks | files | medium | CL-CHECK: official | 2027-01-02 | conditional | replace |
| L10 | Validation stops | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L11 | Validation stops | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L12 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | review |
| L13 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L14 | Held for review | files | high | CL-CHECK: official | 2027-01-02 | no | remove |
| L15 | Blocks | documentation | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L16 | Blocks | documentation | high | CL-CHECK: official | 2027-01-02 | no | add |
| L17 | Warning | manifest | medium | CL-MANIFEST: official, BR-PORTAL: portal_observed | 2027-01-02 | conditional | edit |
| L18 | Blocks | manifest | medium | CL-CHECK: official, CL-MANIFEST: official | 2027-01-02 | no | edit |
| L19 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L20 | Blocks | manifest | high | CL-CHECK: official | 2027-01-02 | no | edit |
| L21 | Blocks | manifest | high | CL-CHECK: official, CL-MANIFEST: official | 2027-01-02 | no | edit |
| L22 | Warning | manifest | high | CL-CHECK: official | 2027-01-02 | no | edit |
| L23 | Warning | manifest | medium | CL-MANIFEST: official | 2027-01-02 | no | edit |
| L24 | Will be refused | files | medium | BR-PORTAL: portal_observed, CL-CHECK: official | 2026-12-31 | no | edit |
| L25 | Blocks | manifest | medium | CL-CHECK: official | 2027-01-02 | no | edit |
| L26 | Blocks | layout | high | CL-CHECK: official | 2027-01-02 | no | rename |
| L27 | Warning | manifest | high | CL-CHECK: official | 2027-01-02 | conditional | edit |
| L28 | Blocks | files | medium | BR-PORTAL: portal_observed, CL-CHECK: official, CL-ISSUE-7024: community | 2026-12-31 | no | remove |
| L29 | Warning | manifest | high | BR-PORTAL: portal_observed, CL-MANIFEST: official | 2027-01-02 | no | review |
| L30 | Warning | manifest | medium | BR-PORTAL: portal_observed, CL-MANIFEST: official | 2026-12-31 | no | review |
| L31 | Held for review | files | high | BR-HOUSE: byterive_recommendation | 2027-01-02 | yes | remove |
| L32 | Held for review | configuration | high | BR-HOUSE: byterive_recommendation | 2027-01-02 | no | edit |

## Descriptions, conflicts and limits

- **B01** The plugin has a command hook. *Conflict:* The checklist does not list command hooks as refused; publishers report that the portal refuses them. *Limit:* Portal text that publishers quote says the rule covers hooks of every type. SubmitReady checks command hooks only, so a prompt, HTTP or mcp_tool hook passes this rule. Awaits Byterive's own Validate run.
- **B02** The plugin has an MCP server that runs on the user's machine. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status. *Limit:* Awaits Byterive's own Validate run.
- **B03** A hook or server command uses another variable, a substitution, a wildcard or an inline program. *Limit:* Wildcards are found by pattern, so an argument holding ? or * can be flagged.
- **B04** A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.
- **B05** An MCP server entry is invalid or its remote address is not https.
- **B06** An MCP server is declared as a .mcpb or .dxt bundle.
- **B07** An MCP server starts through a shell or a package script.
- **B08** A hook or server runs something the validator may not follow. *Limit:* An approximation: variables and substitutions inside scripts are not checked.
- **B09** A launcher runs a package that is unpinned, or pinned without Verified status. *Limit:* That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.
- **B10** Something the plugin runs installs packages or fetches code. *Limit:* The checklist states the refusal for Verified organizations; applying it to all is our reading.
- **B11** A root lockfile makes Claude Code install packages. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status.
- **B12** A package-manager settings file is in the plugin. *Limit:* The file's name decides; its content is not read for a registry or proxy setting.
- **B13** A file or server header holds what looks like a credential. *Limit:* Found by pattern: it can miss a secret and can flag one that is not real.
- **B14** The plugin reads a credential from the user's environment and sends it. *Limit:* Found by pattern.
- **B15** Code uses the network and the README does not say so. *Limit:* Judged by a list of words in the README.
- **B16** Code looks minified. *Limit:* The line-length limits are ours.
- **B17** The README does not name a script, hook or server. *Limit:* Naming each script file is Byterive's advice; the checklist asks to describe what runs.
- **B18** hooks/hooks.json is invalid or an HTTP hook is not https. *Limit:* Hook event and type names are not checked.
- **B19** A server sets an environment variable that changes how packages run. *Limit:* The checklist says this for pinned lockfile servers; SubmitReady warns for every server.
- **B20** A skill or command pre-approves more than read tools beside an install.
- **B21** Text holds words the directory's policy check may match. *Limit:* The word patterns are rebuilt from one report.
- **L01** The folder has no .claude-plugin/plugin.json.
- **L02** plugin.json is not one readable JSON object. *Limit:* The checklist names syntax errors only in passing; that they block is our reading.
- **L03** The plugin has a top-level bin/ folder. *Limit:* The pages state that it stops installation on claude.ai and Cowork; that the directory blocks it is our reading. One publisher reports it refused as a Verified-only item.
- **L04** A macOS or Windows system file is in the plugin.
- **L05** A file name is not valid on both Windows and macOS.
- **L06** Two names differ only by capital letters.
- **L07** A folder on the path to the plugin has characters outside letters, digits, dots, hyphens and underscores. *Limit:* The portal path's capitals are not checked.
- **L08** A .gitattributes file sets export-ignore, export-subst or a filter. *Limit:* Other attributes that rewrite contents are not checked.
- **L09** A symbolic link, junction, submodule or Git LFS pointer is committed. *Limit:* The checklist blocks only where the plugin loads the entry and warns elsewhere; SubmitReady blocks every one.
- **L10** A file is 5 MiB or larger.
- **L11** The repository is too large or holds too many files and folders. *Limit:* The 50 MiB archive limit is estimated from unpacked size.
- **L12** A file that is not an image or font is 256 KiB or larger.
- **L13** The plugin has more than 512 files.
- **L14** A file is not text, a whole PNG, JPEG, GIF or WebP image, or a font. *Limit:* Portal text quoted in the community issue lists ICO among accepted images; the checklist holds .ico, so that finding is rated medium.
- **L15** There is no README of at least 40 words outside code. *Limit:* SubmitReady also leaves out inline code, which the checklist does not mention.
- **L16** There is no LICENSE file and no license field.
- **L17** The listing icon is missing, unreadable, not square or not where expected. *Limit:* The reference asks for an image path. That a missing or non-square icon matters is Byterive's advice; the expected location comes from one portal report. One publisher reports that the portal flagged the icon field itself and accepted only .claude-plugin/icon.png with no field.
- **L18** The plugin name breaks the pattern, is reserved or is only generic words. *Limit:* The list of generic words is SubmitReady's own.
- **L19** displayName or author.name holds invisible characters or mixes writing systems. *Limit:* Mixed scripts are judged by Unicode names, so a name in Japanese can be flagged.
- **L20** A component key is misspelled or sits inside experimental.
- **L21** A component path climbs out, is absolute or does not start with ./. *Limit:* The reference lets mcpServers name an https:// bundle; SubmitReady still reports it, rated medium.
- **L22** description, version or author is not set.
- **L23** A listing link is not https. *Limit:* The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our choice of result.
- **L24** Code names a bundled image or font. *Conflict:* The checklist says held; the portal report refused it without Verified status.
- **L25** A skill, command or agent has front matter that is missing, broken or has no text description. *Limit:* SubmitReady reads a simple subset of YAML.
- **L26** A component folder or file is not spelled as Claude Code expects.
- **L27** plugin.json names hooks/hooks.json, which loads by itself.
- **L28** A file type or size the portal accepted only from Verified organizations. *Conflict:* The checklist says held; publishers report the portal refuses it without Verified status. *Limit:* The categories are rebuilt from one report; portal text quoted in the community issue matches them.
- **L29** plugin.json has a field Claude Code does not recognize.
- **L30** plugin.json has the icon field, which only the directory reads. *Limit:* The reference says claude plugin validate (2.1.281 on) does not report this field, so the warning rests on the portal report alone.
- **L31** An environment file, found by its name and never opened.
- **L32** A configuration file the plugin names is missing, unreadable, unsupported or invalid.

The fix text of each rule is in `rules list`; it is not repeated here.
