"""Provisional advisory rules (B22-B25, L33-L34). Every finding is a warning: none of them blocks.

Each rests on a community report, or on a policy sentence that no page turns into a submission check.
"""
import re

from ..core import configs
from ..core.engine import SRC_POLICY, SRC_VERIFIED_ISSUE, found, rule
from .common import _paths
from .readers import (LOCKFILES, _run_text, allowed_tools, hook_entries, hook_type, mcp_servers,
                      readme_text, run_sources)

HOOKS_FILE = "hooks/hooks.json"
MANIFEST = ".claude-plugin/plugin.json"


def _unverified(ctx):
    return not ctx.options.verified


def _installs_from_lockfile(ctx):
    return ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES)


def _experimental(ctx):
    value = (ctx.manifest or {}).get("experimental")
    return value if isinstance(value, dict) else {}


@rule("B22", "Pre-approved tools beyond the read tools (unconfirmed)", "warning", SRC_VERIFIED_ISSUE,
      "Without Verified status, consider limiting allowed-tools to Read, Grep, Glob and LS. Only publisher reports "
      "ask for this where the plugin installs nothing.",
      applies=lambda ctx: _unverified(ctx) and not _installs_from_lockfile(ctx))
def approved_tools_without_install(ctx):
    for rel, other in allowed_tools(ctx):
        yield found("allowed-tools", "%s pre-approves %s; publishers report a refusal without Verified status "
                    "(unconfirmed)" % (rel, ", ".join(other)), rel)


@rule("B23", "Monitor (provisional)", "warning", SRC_VERIFIED_ISSUE,
      "A monitor runs a command on the user's machine. Without Verified status, consider leaving it out.",
      applies=_unverified)
def monitors(ctx):
    why = "a publisher reports that the portal refused a monitor without Verified status (unconfirmed)"
    if ctx.exists("monitors/monitors.json"):
        yield found("file", "monitors/monitors.json declares monitors; %s" % why, "monitors/monitors.json")
    declared = _experimental(ctx).get("monitors") or (ctx.manifest or {}).get("monitors")
    if declared and list(_paths(declared)) != ["./monitors/monitors.json"]:
        yield found("manifest", "plugin.json declares monitors; %s" % why, MANIFEST)


@rule("B24", "Text or command that fetches what Claude then follows (provisional)", "warning", SRC_POLICY,
      "Ship the instructions and code in the plugin. The directory policy bars software that directs Claude to "
      "pull behavioral instructions from outside sources and execute them.")
def runtime_fetch(ctx):
    for rel in ctx.files:
        if not (rel.endswith(".md") and rel.startswith(("skills/", "commands/", "agents/"))):
            continue
        for n, line in enumerate((ctx.text(rel) or "").splitlines(), 1):
            if FETCH_INSTRUCTIONS.search(line):
                yield found("instructions", "line %d tells Claude to fetch instructions from an address" % n, rel,
                            line=n)
    for where, text, tag in run_sources(ctx):
        src = where.split(" (")[0]
        if PIPED_DOWNLOAD.search(_run_text(where, text)):
            yield found("piped:%s" % tag, "%s pipes a download into an interpreter" % where, src)


VERB = r"(?:fetch|download|retrieve|load|read|get|pull)"
WHAT = r"(?:instructions?|prompts?|rules|guidelines|playbook|system prompt)"
FETCH_INSTRUCTIONS = re.compile(r"(?i)\b%s\b[^.\n]{0,60}\b%s\b[^\n]{0,80}https?://|"
                                r"\b%s\b[^\n]{0,80}https?://\S+[^\n]{0,60}\b(?:follow|obey|execute|apply)\b"
                                % (VERB, WHAT, VERB))
PIPED_DOWNLOAD = re.compile(r"(?i)\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n;&]*\|\s*"
                            r"(sudo\s+)?(sh|bash|zsh|python3?|node|ruby|perl|iex|Invoke-Expression)\b")
LOCAL_HOST = re.compile(r"(?i)^(https?|wss?)://(localhost|127\.0\.0\.1|\[::1\])([:/]|$)")


def _remote_connections(ctx):
    """Names of the remote servers and HTTP hooks the plugin declares."""
    names = []
    for src, name, cfg in mcp_servers(ctx):
        if isinstance(cfg, dict) and "command" not in cfg and "url" in cfg \
                and not LOCAL_HOST.match(str(cfg.get("url"))):
            names.append("server %s" % name)
    names += ["an HTTP hook (%s)" % event for src, event, h in hook_entries(ctx) if hook_type(h) == "http"]
    return names


@rule("B25", "Remote service without a privacy policy link (provisional)", "warning", SRC_POLICY,
      "Set privacyPolicyUrl in plugin.json to an https:// page that says what is collected, used and kept, or link "
      "it from the README.")
def privacy_policy(ctx):
    names = _remote_connections(ctx)
    if not names or str((ctx.manifest or {}).get("privacyPolicyUrl", "")).startswith("https://"):
        return
    readme = readme_text(ctx)
    if readme is None:
        return
    if re.search(r"(?i)privacy[^\n]{0,120}https://|https://\S*privacy", readme):
        return
    yield found("no-link", "the plugin connects to %s and gives no privacy policy link"
                % ", ".join(names[:3]), MANIFEST)


@rule("L33", "Mod (provisional)", "warning", SRC_VERIFIED_ISSUE,
      "Without Verified status, consider leaving the hooks modules out: publishers report the portal refuses mods.",
      applies=_unverified)
def mods(ctx):
    why = "publishers report that the portal refuses mods without Verified status (the checklist does not say so)"
    configs.mark(ctx, "hooks")  # a hook file that can't be read may name a module
    raw = (ctx.manifest or {}).get("hooks")
    items = raw if isinstance(raw, list) else [raw]
    named = [configs.normalize(i) for i in items if isinstance(i, str) and i.lower().endswith(".json")]
    for rel in dict.fromkeys([HOOKS_FILE] + [n for n in named if n]):
        if not ctx.exists(rel):
            continue
        value, error = ctx.json_file(rel)
        if error is None and isinstance(value, dict) and value.get("modules"):
            yield found("hooks-file" if rel == HOOKS_FILE else "hooks-file:%s" % rel,
                        "%s loads a hooks module; %s" % (rel, why), rel)
    for item in items:
        if isinstance(item, dict) and item.get("modules"):
            yield found("manifest", "plugin.json loads a hooks module; %s" % why, MANIFEST)


@rule("L34", "Workflows (provisional)", "warning", SRC_VERIFIED_ISSUE,
      "Without Verified status, consider leaving workflows out: a publisher reports the portal refused them.",
      applies=_unverified)
def workflows(ctx):
    why = "a publisher reports that the portal refused workflows without Verified status (unconfirmed)"
    if any(f.startswith("workflows/") for f in ctx.files):
        yield found("folder", "the plugin has a workflows/ folder; %s" % why, "workflows/")
    elif (ctx.manifest or {}).get("workflows"):
        yield found("manifest", "plugin.json names workflows; %s" % why, MANIFEST)
