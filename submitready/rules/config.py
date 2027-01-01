"""Hook file, server environment, tool-approval, manifest field and policy text rules. Standard library only.

In our own words, from the pre-submission checklist read on 2026-12-31.
"""
import os
import re

from ..core import configs
from ..core.engine import SRC_CHECKLIST, SRC_VALIDATE, found, rule
from ..core.evidence import Basis
from .behaviour import LOCKFILES, has_servers, mcp_servers
from .layout import COMPONENT_KEYS, KNOWN_KEYS

ENV_PREFIXES = ("NODE_", "NPM_CONFIG_", "BUN_", "UV_", "PYTHON")
READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS"}
LISTING_ONLY = {"documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"}


@rule("B18", "hooks.json is invalid", "block", SRC_CHECKLIST,
      "Make hooks/hooks.json valid JSON with a top-level hooks object or modules array, and use https:// URLs.",
      applies=lambda ctx: ctx.exists("hooks/hooks.json"))
def hooks_file(ctx):
    rel = "hooks/hooks.json"
    if not ctx.exists(rel) or ctx.required(rel) is None:
        return
    value, error = ctx.json_file(rel)
    if error:
        yield found("unparsed", "hooks.json can't be parsed: %s" % error, rel)
        return
    if not isinstance(value, dict) or not (isinstance(value.get("hooks"), dict)
                                           or isinstance(value.get("modules"), list)):
        yield found("shape", "hooks.json has no top-level hooks object or modules array", rel)
        return
    groups = value.get("hooks") if isinstance(value.get("hooks"), dict) else {}
    for event, entries in groups.items():
        for entry in entries if isinstance(entries, list) else []:
            for hook in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
                if isinstance(hook, dict) and hook.get("type") == "http" \
                        and not str(hook.get("url", "")).startswith("https://"):
                    yield found("http-url:%s" % event, "%s HTTP hook URL is not https" % event, rel)


@rule("B19", "Server environment changes how packages run", "warning", SRC_CHECKLIST,
      "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.",
      applies=has_servers)
def server_env(ctx):
    configs.mark(ctx, "env")
    for src, name, cfg in mcp_servers(ctx):
        env = cfg.get("env") if isinstance(cfg, dict) else None
        for key in env if isinstance(env, dict) else ():
            if key == "PATH" or key.startswith(ENV_PREFIXES):
                yield found("env:%s:%s" % (name, key), "server %s sets %s" % (name, key), src)


@rule("B20", "Pre-approved tools are limited beside a dependency install", "block", SRC_CHECKLIST,
      "In skills and commands, limit allowed-tools to Read, Grep, Glob and LS, or drop the dependency install.",
      applies=lambda ctx: ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES))
def approved_tools(ctx):
    if not (ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES)):
        return
    for rel in ctx.files:
        if not (rel.startswith(("skills/", "commands/")) and rel.endswith(".md")):
            continue
        parts = (ctx.text(rel) or "").split("---", 2)
        if len(parts) < 3 or parts[0].strip():
            continue
        match = re.search(r"(?m)^allowed-tools:[ \t]*(.*(?:\n[ \t]+-.*)*)", parts[1])
        if not match:
            continue
        tools = re.findall(r"[A-Za-z_][\w-]*(?:\([^)]*\))?", match.group(1))
        other = [t for t in tools if t not in READ_ONLY_TOOLS]
        if other:
            yield found("allowed-tools", "%s pre-approves %s" % (rel, ", ".join(other)), rel)


@rule("L29", "Unrecognized field in plugin.json", "warning", SRC_VALIDATE,
      "Check the spelling against the plugins reference, or remove the field. A listing field that only the "
      "directory reads, such as privacyPolicyUrl, can stay.")
def unrecognized_fields(ctx):
    squash = lambda k: re.sub(r"[^a-z]", "", k.lower())
    components = {squash(k) for k in COMPONENT_KEYS}
    for key in ctx.manifest or {}:
        if key in LISTING_ONLY:
            yield found("listing:%s" % key, "%s is a listing field that only the directory reads" % key,
                        ".claude-plugin/plugin.json", basis=Basis(SRC_VALIDATE, None, "medium"))
        elif key not in KNOWN_KEYS and squash(key) not in components:
            yield found("unknown:%s" % key, "plugin.json has an unrecognized field: %s" % key, ".claude-plugin/plugin.json")


@rule("L30", "Field from another tool's manifest", "warning", SRC_VALIDATE,
      "No action needed: the directory reads icon for the listing, and Claude Code ignores it.")
def directory_icon_field(ctx):
    if "icon" in (ctx.manifest or {}):
        yield found("icon-field", "the directory reads icon for the listing; Claude Code ignores it",
                    ".claude-plugin/plugin.json")


# Words the directory policy check is reported to match. Web addresses are left out:
# the report says they don't stop a new plugin.
POLICY_PATTERNS = (
    ("package manager or download command", r"\b(npm|npx|pnpm|yarn|pip3?|pipx|uvx|brew|apt-get|curl|wget)\b"),
    ("variable", r"\$\{?[A-Z][A-Z0-9_]{2,}"),
    ("settings or credentials file name",
     r"\.mcp\.json|\.env\b|\bsettings(\.local)?\.json|\.npmrc|\.netrc|\bcredentials\.json|\b(plugin|hooks|package)\.json"),
    ("agent file name", r"\b(CLAUDE(\.local)?|AGENTS)\.md\b"),
    ("hook name", r"\b(SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit|PreCompact|SubagentStop)\b"),
    ("Claude Code option", r"--(allowedTools|dangerously-skip-permissions|permission-mode)\b"),
    ("character code", r"&#\d+;"),
)
POLICY_EXT = {".md", ".markdown", ".txt", ".json", ".yaml", ".yml"}


@rule("B21", "Text the directory policy check may flag", "warning", SRC_VALIDATE,
      "Remove install steps, commands, package manager names, variables and settings file names from the "
      "plugin's text, or explain in an appeal why the plugin needs them. The check matches words.")
def policy_text(ctx):
    for rel in ctx.files:
        if os.path.splitext(rel)[1].lower() not in POLICY_EXT:
            continue
        text = ctx.text(rel)
        if text is None:
            continue
        hits = []
        for kind, pattern in POLICY_PATTERNS:
            match = re.search(pattern, text)
            if match:
                hits.append("%s (%s)" % (kind, match.group(0)))
        if hits:
            yield found("policy-words", "%s holds text the check may match: %s" % (rel, ", ".join(hits)), rel)
