"""How the rules read hooks, servers, scripts and the README. No rules are registered here."""
import os
import re

from ..core import configs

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
        if hook_type(h) == "command" and h.get("command"):
            out.append(("%s (%s hook)" % (src, event), str(h["command"]), "hook:%s:%s" % (src, event)))
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if cmd:
            out.append(("%s (server %s)" % (src, name), cmd, "server:%s:%s" % (src, name)))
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
