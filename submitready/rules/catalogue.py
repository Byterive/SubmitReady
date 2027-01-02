"""Every rule's metadata. Standard library only.

The id, title, result, first source and fix step stay with the rule's check. Everything else is here.
"also" adds evidence beside the first source. "conflicts" says how sources disagree, goes with a link
marked as disagreeing, and rules out high confidence. "verified" is the day the rule was last compared
with its sources. "publisher" is not_verified where the result is only for publishers without Verified
status; "verified_effect" says what a Verified publisher gets where that differs. "effect" comes from EFFECT_OF below;
every rule is listed there by name, so a new rule has none until someone decides.
"""
from ..core.evidence import Basis
from ..core.engine import (SRC_CHECKLIST, SRC_COMPONENTS, SRC_GIT_ATTRIBUTES, SRC_HOOKS, SRC_LOADING, SRC_MANIFEST, SRC_MCP,
                           SRC_MODS, SRC_ORG_SYNC, SRC_VALIDATE, SRC_VERIFIED_ISSUE)

READ = "2027-01-02"  # compared with the official pages and the community issue as read that day
SEEN = "2026-12-31"  # rests on the portal report of that day, not seen again since
META = {}

# What goes wrong. submission: the directory's checks report it, as published or as publishers report; nothing is
# claimed about Claude Code. runtime: Claude Code does not load or run it, and no directory result is published.
# both: the pages read say both. house: SubmitReady's own check.
EFFECT_OF = {rule_id: effect for effect, ids in (
    ("runtime", "B26 B27 L35 L36"),
    ("both", "B04 B05 B18 L03 L21 L25 L26"),
    ("house", "L17 L31 L32"),
    ("submission", "B01 B02 B03 B06 B07 B08 B09 B10 B11 B12 B13 B14 B15 B16 B17 B19 B20 B21 B22 B23 B24 B25 "
                   "L01 L02 L04 L05 L06 L07 L08 L09 L10 L11 L12 L13 L14 L15 L16 L18 L19 L20 L22 L23 L24 L27 L28 "
                   "L29 L30 L33 L34"),
) for rule_id in ids.split()}


def _meta(rule_id, category, confidence, action, description, automatic="no", also=(), conflicts="", notes="",
          publisher="all", verified=READ, verified_effect=""):
    example = "test_rule_examples.RuleExamples.test_%s_" % rule_id
    META[rule_id] = {"category": category, "confidence": confidence, "action": action, "description": description,
                     "automatic": automatic, "also": tuple(also), "conflicts": conflicts, "notes": notes,
                     "publisher": publisher, "verified": verified, "verified_effect": verified_effect,
                     "manifest_versions": "any", "effect": EFFECT_OF.get(rule_id),
                     "passing_test": example + "passes", "failing_test": example + "fails"}


REFUSED_NOT_HELD = "The checklist says held; publishers report the portal refuses it without Verified status."

# ---- folder, files and manifest
_meta("L01", "layout", "high", "add", "The folder has no .claude-plugin/plugin.json.")
_meta("L02", "manifest", "medium", "edit", "plugin.json is not one readable JSON object.",
      notes="The checklist names syntax errors only in passing; that they block is our reading.")
_meta("L03", "layout", "medium", "move", "The plugin has a top-level bin/ folder.", automatic="conditional",
      also=[Basis(SRC_ORG_SYNC)],
      notes="The pages state that it stops installation on claude.ai and Cowork; that the directory blocks it is our "
            "reading. One publisher reports it refused as a Verified-only item.")
_meta("L04", "files", "high", "remove", "A macOS or Windows system file is in the plugin.", automatic="yes")
_meta("L05", "layout", "high", "rename", "A file name is not valid on both Windows and macOS.")
_meta("L06", "layout", "high", "rename", "Two names differ only by capital letters.")
_meta("L07", "layout", "high", "move", "A folder on the path to the plugin has characters outside letters, digits, "
      "dots, hyphens and underscores.", notes="The portal path's capitals are not checked.")
_meta("L08", "layout", "high", "edit", "A .gitattributes file sets export-ignore, export-subst, a filter or another "
      "attribute that rewrites contents.", automatic="conditional", also=[Basis(SRC_GIT_ATTRIBUTES)],
      notes="The checklist names export-ignore, export-subst and filter. That ident, working-tree-encoding (stops) and "
            "eol=crlf (warning) count as rewriting is read from Git's documentation and rated low. text=auto and eol=lf "
            "are not reported. The fixed copy removes only export and filter lines.")
_meta("L09", "files", "medium", "replace", "A symbolic link, junction, submodule or Git LFS pointer is committed.",
      automatic="conditional", also=[Basis(SRC_LOADING)],
      notes="Blocks where the plugin loads the entry: component folders and files, paths plugin.json names and paths "
            "read through CLAUDE_PLUGIN_ROOT. Warns elsewhere. Which entries load is SubmitReady's reading, and a file "
            "that a running script imports by itself is not followed. Where the content was not inspected, the check "
            "counts as incomplete. Links are read, never followed.")
_meta("L10", "files", "high", "remove", "A file is 5 MiB or larger.")
_meta("L11", "files", "high", "remove", "The repository is too large or holds too many files and folders.",
      notes="The 50 MiB archive limit is estimated from unpacked size.")
_meta("L12", "files", "high", "review", "A file that is not an image or font is 256 KiB or larger.")
_meta("L13", "files", "high", "remove", "The plugin has more than 512 files.")
_meta("L14", "files", "high", "remove", "A file is not text, a whole PNG, JPEG, GIF or WebP image, or a font.",
      notes="The checklist holds .ico. Portal text quoted in the community issue lists ICO among images in its rule for "
            "publishers without Verified status, which is another rule, so .ico is still held and rated medium.")
_meta("L15", "documentation", "medium", "edit", "There is no README of at least 40 words outside code blocks.",
      notes="Inline code counts: the checklist leaves out only code blocks. Comments and link addresses are counted, and "
            "a README that reaches 40 only with them gets a warning. Japanese or Chinese text without spaces that "
            "would pass at two characters a word is held, because the counting method is not documented. Indented code "
            "blocks are left out as Markdown defines them; list content is counted. Block quotes are not parsed.")
_meta("L16", "documentation", "high", "add", "There is no LICENSE file and no license field.")
_meta("L17", "manifest", "medium", "edit", "The listing icon is missing, unreadable, not square or not where "
      "expected.", automatic="conditional", also=[Basis(SRC_VALIDATE), Basis(SRC_VERIFIED_ISSUE, conflicts=True)],
      conflicts="The reference lists icon as a listing field; one publisher reports the portal flagging the field itself.",
      notes="The reference asks for an image path. That a missing or non-square icon matters is Byterive's advice; the "
            "expected location comes from one portal report. The fixed copy copies the image there and never adds or "
            "changes the icon field.")
_meta("L18", "manifest", "medium", "edit", "The plugin name breaks the pattern, is reserved or is only generic words.",
      also=[Basis(SRC_MANIFEST)], notes="The list of generic words is SubmitReady's own.")
_meta("L19", "manifest", "medium", "edit", "displayName or author.name holds invisible characters or mixes writing "
      "systems.", notes="Writing systems are judged by Unicode names. Han with kana, hangul or bopomofo counts as one "
            "system. Latin beside one of those is a warning, our reading of one writing system.")
_meta("L20", "manifest", "high", "edit", "A component key is misspelled or sits inside experimental.")
_meta("L21", "manifest", "high", "edit", "A component path climbs out, is absolute or does not start with ./.",
      also=[Basis(SRC_MANIFEST)],
      notes="An https:// bundle in mcpServers is allowed here, as the reference allows it; B06 reports the bundle. "
            "Command map sources, experimental themes and monitors paths and their top-level forms are read too; for "
            "themes and monitors the source is the reference, not the checklist.")
_meta("L22", "manifest", "high", "edit", "description, version or author is not set.")
_meta("L23", "manifest", "medium", "edit", "A listing link is not https.",
      notes="The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our "
            "choice of result.")
_meta("L24", "files", "medium", "edit", "Code names a bundled image or font.", also=[Basis(SRC_CHECKLIST, conflicts=True)],
      conflicts="The checklist says held; the portal report refused it without Verified status.", verified=SEEN,
      verified_effect="held instead of refused")
_meta("L25", "manifest", "medium", "edit", "A skill, command or agent has front matter that is missing, broken or "
      "has no text description.", notes="SubmitReady reads a simple subset of YAML.")
_meta("L26", "layout", "high", "rename", "A component folder or file is not spelled as Claude Code expects.")
_meta("L27", "manifest", "high", "edit", "plugin.json names hooks/hooks.json, which loads by itself.",
      automatic="conditional")

# ---- Verified-only files, policy text, manifest fields
_meta("L28", "files", "medium", "remove", "A file type or size the portal accepted only from Verified "
      "organizations.", also=[Basis(SRC_CHECKLIST, conflicts=True), Basis(SRC_VERIFIED_ISSUE)], publisher="not_verified",
      verified=SEEN, verified_effect="the rule is not run", conflicts=REFUSED_NOT_HELD,
      notes="The categories are rebuilt from one report; portal text quoted in the community issue matches them.")
_meta("L29", "manifest", "high", "review", "plugin.json has a field Claude Code does not recognize, or one in a place "
      "it no longer belongs.", also=[Basis(SRC_MANIFEST)],
      notes="Listing fields and top-level themes and monitors are notes.")
_meta("L30", "manifest", "medium", "review", "plugin.json has the icon field, which only the directory reads.",
      also=[Basis(SRC_MANIFEST), Basis(SRC_VERIFIED_ISSUE, conflicts=True)], verified=SEEN, conflicts="The reference lists icon as a listing field; one publisher reports the portal flagging the field itself.",
      notes="The reference says claude plugin validate (2.1.281 on) does not report this field, so the warning rests "
            "on reports.")
_meta("L31", "files", "high", "remove", "An environment file, found by its name and never opened.", automatic="yes")
_meta("L32", "configuration", "high", "edit", "A configuration file the plugin names is missing, unreadable, "
      "unsupported or invalid.")

# ---- hooks and servers
_meta("B01", "hooks", "low", "remove", "The plugin has a command hook.", also=[Basis(SRC_CHECKLIST, conflicts=True)],
      conflicts="The checklist does not list command hooks as refused; publishers report that the portal refuses them.",
      publisher="not_verified", verified_effect="a note",
      notes="Portal text that publishers quote says the rule covers hooks of every type. SubmitReady checks command "
            "hooks only, so a prompt, HTTP or mcp_tool hook passes this rule. Awaits Byterive's own Validate run.")
_meta("B02", "mcp", "low", "replace", "The plugin has an MCP server that runs on the user's machine.",
      also=[Basis(SRC_CHECKLIST, conflicts=True)], conflicts=REFUSED_NOT_HELD, publisher="not_verified",
      verified_effect="a note", notes="Awaits Byterive's own Validate run.")
_meta("B03", "hooks", "medium", "edit", "A hook or server command uses another variable, a substitution, a wildcard "
      "or an inline program.", notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. They are held, not blocked. Wildcards are found by pattern, so an argument holding ? or * can be flagged.")
_meta("B04", "hooks", "high", "edit", "A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.",
      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred.")
_meta("B05", "mcp", "high", "edit", "An MCP server entry is invalid or its remote address is not https.",
      also=[Basis(SRC_MCP)],
      notes="The checklist lists the types http, sse and ws. Claude Code also loads streamable-http, which is still "
            "reported, rated medium. An sdk server is blocked because only an SDK host can register one.")
_meta("B06", "mcp", "high", "replace", "An MCP server is declared as a .mcpb or .dxt bundle.")
_meta("B07", "mcp", "high", "edit", "An MCP server starts through a shell or a package script.")
_meta("B08", "hooks", "medium", "edit", "A hook or server runs something the validator may not follow.",
      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. An approximation: variables and substitutions inside scripts are not checked.")

# ---- packages
_meta("B09", "packages", "medium", "edit", "A launcher runs a package that is unpinned, or pinned without Verified "
      "status.", verified_effect="a pinned package is held instead of blocked",
      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.")
_meta("B10", "packages", "medium", "remove", "Something the plugin runs installs packages or fetches code.",
      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. The checklist states the refusal for Verified organizations. Without Verified status the same result is "
            "marked inferred: only Verified organizations may run packages at all.")
_meta("B11", "packages", "medium", "review", "A root lockfile makes Claude Code install packages.",
      also=[Basis(SRC_VERIFIED_ISSUE, conflicts=True)], conflicts=REFUSED_NOT_HELD)
_meta("B12", "packages", "medium", "remove", "A package-manager settings file is in the plugin.",
      notes="The file's name decides; its content is not read for a registry or proxy setting.")

# ---- credentials and disclosure
_meta("B13", "credentials", "medium", "remove", "A file or server header holds what looks like a credential.",
      notes="Found by pattern: it can miss a secret and can flag one that is not real.")
_meta("B14", "credentials", "medium", "review", "The plugin reads a credential from the user's environment and sends "
      "it.", notes="Found by pattern.")
_meta("B15", "disclosure", "low", "edit", "Code uses the network and the README does not say so.",
      notes="Judged by a list of words in the README.")
_meta("B16", "files", "medium", "replace", "Code looks minified.", notes="The line-length limits are ours.")
_meta("B17", "disclosure", "low", "edit", "The README does not name a script, hook or server.",
      notes="Naming each script file is Byterive's advice; the checklist asks to describe what runs.")
_meta("B18", "hooks", "high", "edit", "hooks/hooks.json is invalid or an HTTP hook is not https.",
      notes="Hook event and type names are not checked.")
_meta("B19", "mcp", "medium", "edit", "A server started with npx or uv run sets an environment variable that changes "
      "how packages run.", notes="The checklist states this for those two forms. Other servers are not reported.")
_meta("B20", "packages", "high", "edit", "A skill or command pre-approves more than read tools beside an install.",
      notes="The checklist states this for npm lockfiles; for a bun lockfile it is marked inferred. The wider claim, "
            "that it applies without an install, is rule B22.")
_meta("B21", "policy", "low", "edit", "Text holds words the directory's policy check may match.",
      verified=SEEN, notes="The word patterns are rebuilt from one report.")

# ---- provisional advisories
_meta("B22", "packages", "low", "review", "A skill or command pre-approves more than read tools, with no install.",
      publisher="not_verified", verified_effect="the rule is not run", notes="Publisher reports only. Provisional.")
_meta("B23", "configuration", "low", "review", "The plugin declares a monitor.", also=[Basis(SRC_COMPONENTS)], publisher="not_verified", verified_effect="the rule is not run",
      notes="One publisher report. Provisional.")
_meta("B24", "disclosure", "low", "edit", "A skill or command fetches instructions, or a download is piped into an "
      "interpreter.", notes="From the directory policy, found by pattern: it misses most rewordings and can flag an "
      "example. Data downloads are not reported. Provisional.")
_meta("B25", "disclosure", "medium", "add", "A remote server or HTTP hook, and no privacy policy link.",
      notes="The policy asks for the link; that no link is visible to a local check is not proof there is none. "
            "Scripts that use the network are not counted. Provisional.")
_meta("L33", "hooks", "low", "review", "The plugin ships a mod.",
      also=[Basis(SRC_MODS), Basis(SRC_CHECKLIST, conflicts=True)], publisher="not_verified", verified_effect="the rule is not run",
      conflicts="The checklist accepts a modules array in hooks.json; publishers report mods refused without Verified "
                "status.", notes="Provisional.")
_meta("L34", "layout", "low", "review", "The plugin has workflows.", publisher="not_verified", verified_effect="the rule is not run", notes="One publisher report. Provisional.")

# ---- what Claude Code itself does not load or run
_meta("L35", "manifest", "high", "edit", "plugin.json names a component path that is not in the plugin.", notes="Only paths plugin.json names are looked for; an absent default folder is fine. A missing "
      "hooks, MCP or LSP file is also held by L32. Paths behind a link or submodule are left to L09.")
_meta("L36", "manifest", "high", "edit", "A component path holds a backslash.",
      notes="Documented for Claude Code on macOS and Linux. What the directory does is not documented.")
_meta("B26", "mcp", "low", "rename", "An MCP server has a name Claude Code keeps for a built-in server.", notes="The page says the reserved names include these five, so the list may be incomplete. It "
      "does not say whether a plugin's server is skipped too.")
_meta("B27", "configuration", "high", "edit", "A shell-form hook, headersHelper or monitor command uses a "
      "${user_config.*} value.",
      also=[Basis(SRC_MCP), Basis(SRC_HOOKS)],
      notes="A hook with args is exec form, where the value is filled in, so it is not reported.")
