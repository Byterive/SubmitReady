"""How the rules read hooks, servers, scripts and the README. No rules are registered here."""
import os
import re

from ..core import configs
from ..core.evidence import Basis
from ..core.engine import SRC_CHECKLIST
from .common import COMPONENT_KEYS, _paths

SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
              ".bat", ".cmd", ".php", ".go", ".rs", ".lua"}


SHELL_EXT = {".sh", ".bash", ".zsh"}
LOCKFILES = ("package-lock.json", "npm-shrinkwrap.json", "bun.lock", "bun.lockb")


def _json_paths(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, str)]
    return []


# The hook types the hooks reference names. A hook with no type is read as a command hook.
HOOK_TYPES = ("command", "http", "mcp_tool", "prompt", "agent")


def hook_type(hook):
    return hook.get("type", "command")


def hook_entries(ctx):
    """Every hook as (source file, event, hook dict)."""
    configs.mark(ctx, "hooks")
    sources = []
    if ctx.exists("hooks/hooks.json"):
        value, err = ctx.json_file("hooks/hooks.json")
        if err is None and isinstance(value, dict):
            sources.append(("hooks/hooks.json", value.get("hooks")))
    m = ctx.manifest or {}
    raw = m.get("hooks")
    items = raw if isinstance(raw, list) else [raw]
    for item in items:
        if isinstance(item, dict):
            sources.append((".claude-plugin/plugin.json", item.get("hooks", item)))
        elif isinstance(item, str) and item.lower().endswith(".json"):
            rel = configs.normalize(item)
            if rel is None or rel == "hooks/hooks.json" or not ctx.exists(rel):
                continue
            value, err = ctx.json_file(rel)
            if err is None and isinstance(value, dict):
                sources.append((rel, value.get("hooks")))
    out = []
    for src, hooks in sources:
        if not isinstance(hooks, dict):
            continue
        for event, matchers in hooks.items():
            for m in matchers if isinstance(matchers, list) else []:
                for h in (m or {}).get("hooks", []) if isinstance(m, dict) else []:
                    if isinstance(h, dict):
                        out.append((src, event, h))
    return out


def mcp_servers(ctx):
    """Every MCP server as (source file, name, config). Bundles appear with config {'bundle': path}."""
    configs.mark(ctx, "mcpServers")
    out = []

    def take(src, value):
        if not isinstance(value, dict):
            return
        servers = value.get("mcpServers", value)
        if isinstance(servers, dict):
            for name, cfg in servers.items():
                out.append((src, name, cfg))

    if ctx.exists(".mcp.json"):
        value, err = ctx.json_file(".mcp.json")
        if err is None:
            take(".mcp.json", value)
    m = ctx.manifest or {}
    raw = m.get("mcpServers")
    items = raw if isinstance(raw, list) else [raw]
    for item in items:
        if isinstance(item, dict):
            take(".claude-plugin/plugin.json", {"mcpServers": item})
        elif isinstance(item, str):
            if item.lower().endswith((".mcpb", ".dxt")):
                out.append((".claude-plugin/plugin.json", os.path.basename(item), {"bundle": item}))
            elif item.lower().endswith(".json"):
                rel = configs.normalize(item)
                if rel is None or rel == ".mcp.json" or not ctx.exists(rel):
                    continue
                value, err = ctx.json_file(rel)
                if err is None:
                    take(rel, value)
    return out


MONITORS_FILE = "monitors/monitors.json"
MANIFEST = ".claude-plugin/plugin.json"


def declared_paths(ctx):
    """(field, path) for every component path plugin.json names. Inline configuration and evals are not paths."""
    m = ctx.manifest or {}
    for key in COMPONENT_KEYS:
        raw = m.get(key)
        if key == "commands" and isinstance(raw, dict):
            for name, entry in raw.items():
                if isinstance(entry, dict) and isinstance(entry.get("source"), str):
                    yield "commands.%s.source" % name, entry["source"]
            continue
        for path in _paths(raw):
            yield key, path
    experimental = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
    for key in ("themes", "monitors"):
        for field, raw in (("experimental.%s" % key, experimental.get(key)), (key, m.get(key))):
            for path in _paths(raw):
                yield field, path


def helper_commands(ctx):
    """(source file, server name, command) for every headersHelper. Read as text, never run."""
    out = []
    for src, name, cfg in mcp_servers(ctx):
        if not isinstance(cfg, dict) or cfg.get("headersHelper") is None:
            continue
        value = cfg["headersHelper"]
        if not isinstance(value, str):
            ctx.incomplete("%s has a headersHelper that is not text (server %s)" % (src, name))
        elif value.strip():
            out.append((src, name, value))
    return out


def _monitor_lists(ctx):
    """(source file, list of monitor entries). A declared value replaces monitors/monitors.json."""
    m = ctx.manifest or {}
    experimental = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
    declared = experimental.get("monitors", m.get("monitors"))
    if isinstance(declared, list) and all(isinstance(e, dict) for e in declared):
        return [(MANIFEST, declared)]
    if declared is None:
        if not ctx.exists(MONITORS_FILE):
            return []
        rel = MONITORS_FILE
    elif isinstance(declared, str):
        rel = configs.normalize(declared)
        if rel is None:
            ctx.incomplete("the monitors file %s is outside the plugin folder" % declared)
            return []
        if not ctx.exists(rel):
            ctx.incomplete("the monitors file %s is not in the plugin folder" % rel)
            return []
    else:
        ctx.incomplete("monitors in plugin.json is neither a path nor a list of monitors")
        return []
    value, error = ctx.json_file(rel)
    if error is not None or not isinstance(value, list) or not all(isinstance(e, dict) for e in value):
        ctx.incomplete("%s could not be read as a list of monitors" % rel)
        return []
    return [(rel, value)]


def monitor_commands(ctx):
    """(source file, monitor name, command) for every monitor. Read as text, never run."""
    out = []
    for src, entries in _monitor_lists(ctx):
        for number, entry in enumerate(entries, 1):
            command = entry.get("command")
            if command is None:
                continue
            if not isinstance(command, str):
                ctx.incomplete("%s has a monitor command that is not text" % src)
            elif command.strip():
                out.append((src, str(entry.get("name", number)), command))
    return out


# Where a command comes from when the checklist's command rows do not name it.
EXTRA = ("helper", "monitor")


def inferred_for(tag, default=None):
    """The checklist names hook and server commands; applying its rows to other commands is our reading."""
    return Basis(SRC_CHECKLIST, "inferred", "low") if tag.split(":")[0] in EXTRA else default


def hook_command(hook):
    """A command hook's command with its args, as text, or None. Read as text, never run."""
    if hook_type(hook) != "command" or not hook.get("command"):
        return None
    return " ".join([str(hook["command"])] + server_args(hook))


def declared_commands(ctx):
    """(source file, command, origin, parts) for every command the configuration names. origin is "" for hooks
    and servers, which the checklist names, and helper or monitor for the others. parts is the command and each
    argument of an exec-form hook (one with args, which no shell reads), and None for everything else."""
    out = []
    for src, event, h in hook_entries(ctx):
        command = hook_command(h)
        if command:
            parts = None if h.get("args") is None else [str(h["command"])] + server_args(h)
            out.append((src, command, "", parts))
    for src, name, cfg in mcp_servers(ctx):
        command = server_command(cfg)
        if command:
            out.append((src, command, "", None))
    out += [(src, command, "helper", None) for src, _, command in helper_commands(ctx)]
    out += [(src, command, "monitor", None) for src, _, command in monitor_commands(ctx)]
    return out


def server_args(cfg):
    """The args list, or [] if it is something else. configs reports a wrong type."""
    args = cfg.get("args")
    return [str(a) for a in args if isinstance(a, (str, int, float))] if isinstance(args, list) else []


def server_command(cfg):
    if not isinstance(cfg, dict) or "command" not in cfg:
        return None
    return " ".join([str(cfg.get("command"))] + server_args(cfg))


def script_files(ctx):
    return [f for f in ctx.files if os.path.splitext(f)[1].lower() in SCRIPT_EXT and f not in ctx.layout.links]


def bang_lines(text):
    return re.findall(r"!`([^`\n]+)`", text)


def run_sources(ctx):
    """(where, text, tag) for everything the plugin itself runs: hook commands, server commands, scripts, !` lines.

    where is for people; tag names the same thing in finding keys and never changes with the wording."""
    out = []
    for src, event, h in hook_entries(ctx):
        command = hook_command(h)
        if command:
            out.append(("%s (%s hook)" % (src, event), command, "hook:%s:%s" % (src, event)))
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if cmd:
            out.append(("%s (server %s)" % (src, name), cmd, "server:%s:%s" % (src, name)))
    for src, name, cmd in helper_commands(ctx):
        out.append(("%s (headersHelper of server %s)" % (src, name), cmd, "helper:%s:%s" % (src, name)))
    for src, name, cmd in monitor_commands(ctx):
        out.append(("%s (monitor %s)" % (src, name), cmd, "monitor:%s:%s" % (src, name)))
    for rel in script_files(ctx):
        text = ctx.text(rel)
        if text is not None:
            out.append((rel, text, "script"))
    for rel in ctx.files:
        if rel.endswith(".md") and (rel.startswith(("skills/", "commands/", "agents/"))):
            text = ctx.text(rel) or ""
            for line in bang_lines(text):
                out.append(("%s (!` line)" % rel, line, "bang"))
    return out


READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS"}


def allowed_tools(ctx):
    """(file, tools) for each skill or command whose front matter pre-approves more than the read tools."""
    for rel in ctx.files:
        if not (rel.startswith(("skills/", "commands/")) and rel.endswith(".md")):
            continue
        parts = (ctx.text(rel) or "").split("---", 2)
        if len(parts) < 3 or parts[0].strip():
            continue
        # A value on the key's line, and list items under it, indented or not.
        match = re.search(r"(?m)^allowed-tools:[ \t]*(.*(?:\n[ \t]*-[ \t].*)*)", parts[1])
        if not match:
            continue
        tools = re.findall(r"[A-Za-z_][\w-]*(?:\([^)]*\))?", match.group(1))
        other = [t for t in tools if t not in READ_ONLY_TOOLS]
        if other:
            yield rel, other


def readme_text(ctx):
    """The README's text, "" if there is none, or None if it is there and could not be read."""
    for name in ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md"):
        if name in ctx.files:
            if ctx.data(name) is None and ctx.state(name) == "unreadable":
                return None
            return ctx.text(name) or ""
    return ""


def has_servers(ctx):
    return bool(mcp_servers(ctx)) or ctx.exists(".mcp.json")


def _run_text(where, text):
    """The parts of text that run commands: every line of a shell script or a hook or server command,
    and only the lines with a process call in other scripts, so a usage note in a docstring doesn't count."""
    rel = where.split(" (")[0]
    ext = os.path.splitext(rel)[1].lower()
    if " (" in where or ext not in SCRIPT_EXT:
        return text
    body = _code_lines(text)
    if ext in SHELL_EXT or ext in (".ps1", ".bat", ".cmd"):
        return body
    return "\n".join(line for line in body.splitlines() if CALL_MARKERS.search(line))


CALL_MARKERS = re.compile(r"\b(subprocess|os\.system|os\.popen|os\.exec\w*|check_call|check_output|Popen|"
                          r"child_process|execSync|execFileSync|spawnSync|spawn|exec|execa|shell_exec|system|"
                          r"Start-Process|Invoke-Expression)\b")


def _code_lines(text):
    """Strip comments from a script so a mention in a comment is not taken for a command."""
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("#", "//", "REM ", "rem ", "::")):
            continue
        lines.append(line)
    return "\n".join(lines)
