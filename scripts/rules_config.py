"""Hook file, server environment, tool-approval and manifest field rules. Standard library only.

In our own words, from the pre-submission checklist read on 2026-12-31.
"""
import re

from engine import SRC_CHECKLIST, SRC_VALIDATE, rule
from rules_behaviour import LOCKFILES, has_servers, mcp_servers
from rules_layout import COMPONENT_KEYS, KNOWN_KEYS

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
        yield "hooks.json can't be parsed: %s" % error, rel
        return
    if not isinstance(value, dict) or not (isinstance(value.get("hooks"), dict)
                                           or isinstance(value.get("modules"), list)):
        yield "hooks.json has no top-level hooks object or modules array", rel
        return
    groups = value.get("hooks") if isinstance(value.get("hooks"), dict) else {}
    for event, entries in groups.items():
        for entry in entries if isinstance(entries, list) else []:
            for hook in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
                if isinstance(hook, dict) and hook.get("type") == "http" \
                        and not str(hook.get("url", "")).startswith("https://"):
                    yield "%s HTTP hook URL is not https" % event, rel


@rule("B19", "Server environment changes how packages run", "warning", SRC_CHECKLIST,
      "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.",
      applies=has_servers)
def server_env(ctx):
    for src, name, cfg in mcp_servers(ctx):
        env = cfg.get("env") if isinstance(cfg, dict) else None
        for key in env if isinstance(env, dict) else ():
            if key == "PATH" or key.startswith(ENV_PREFIXES):
                yield "server %s sets %s" % (name, key), src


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
            yield "%s pre-approves %s" % (rel, ", ".join(other)), rel


@rule("L29", "Unrecognized field in plugin.json", "warning", SRC_VALIDATE,
      "Check the spelling against the plugins reference, or remove the field. A listing field that only the "
      "directory reads, such as privacyPolicyUrl, can stay.")
def unrecognized_fields(ctx):
    squash = lambda k: re.sub(r"[^a-z]", "", k.lower())
    components = {squash(k) for k in COMPONENT_KEYS}
    for key in ctx.manifest or {}:
        if key in LISTING_ONLY:
            yield "%s is a listing field that only the directory reads" % key, ".claude-plugin/plugin.json"
        elif key not in KNOWN_KEYS and squash(key) not in components:
            yield "plugin.json has an unrecognized field: %s" % key, ".claude-plugin/plugin.json"


@rule("L30", "Field from another tool's manifest", "warning", SRC_VALIDATE,
      "No action needed: the directory reads icon for the listing, and Claude Code ignores it.")
def directory_icon_field(ctx):
    if "icon" in (ctx.manifest or {}):
        yield "the directory reads icon for the listing; Claude Code ignores it", ".claude-plugin/plugin.json"
