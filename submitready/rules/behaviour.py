"""Hook and MCP server rules (B01-B08): what a plugin runs and connects to.

Each rule says what the plugin directory checks, in our own words, with the
page it comes from.
"""
import os
import posixpath
import re

from ..core.engine import SRC_CHECKLIST, SRC_MCP, SRC_VERIFIED_ISSUE, found, rule
from ..core.evidence import Basis
from ..core.redact import redact
# The readers are also importable from here, where they used to be defined.
from .readers import (HOOK_TYPES, LOCKFILES, SCRIPT_EXT, SHELL_EXT, _code_lines, _run_text, bang_lines, has_servers,
                      hook_entries, hook_type, mcp_servers, readme_text, run_sources, script_files, server_args,
                      server_command, declared_commands, inferred_for)
from .packages import INSTALL_RE, LAUNCHER_RE

INLINE_PROGRAM_RE = re.compile(r"\b(python3?|node|bash|sh|zsh|perl|ruby|deno|bun)\s+(-c|-e|--eval)\b")
ALLOWED_VARS = re.compile(r"^\$\{(CLAUDE_PLUGIN_ROOT|user_config\.[A-Za-z0-9_]+)\}$")


@rule("B01", "Command hook", "block", SRC_VERIFIED_ISSUE,
      "Without Verified status, remove command hooks from hooks/hooks.json and plugin.json, and turn each one into "
      "a skill step or an opt-in script the README explains. With Verified status, run with --verified.")
def command_hooks(ctx):
    for src, event, h in hook_entries(ctx):
        if hook_type(h) == "command":
            cmd = redact(str(h.get("command", "")))[:80]
            if ctx.options.verified:
                yield found("hook:%s:%s" % (event, cmd), "%s hook runs %s; allowed for Verified organizations" % (event, cmd),
                            src, "note")
            else:
                yield found("hook:%s:%s" % (event, cmd),
                            "%s hook runs %s; the portal has refused command hooks from organizations without "
                            "Verified status since about November 2026 (reported, not in the checklist)" % (event, cmd), src)


@rule("B02", "Local MCP server", "block", SRC_VERIFIED_ISSUE,
      "Without Verified status, use a remote server (type http, sse or ws with an https:// url) or leave the "
      "server out. With Verified status, run with --verified.", applies=has_servers)
def local_servers(ctx):
    for src, name, cfg in mcp_servers(ctx):
        if isinstance(cfg, dict) and "command" in cfg:
            if ctx.options.verified:
                yield found("server:%s" % name, "server %s runs on the user's machine; allowed for Verified organizations"
                            % name, src, "note")
            else:
                yield found("server:%s" % name, "server %s runs on the user's machine; the portal has refused these from "
                            "organizations without Verified status (reported, not in the checklist)" % name, src)


def _path_problems(cmd):
    """(code, words) for each thing in a command that keeps its paths from being followed."""
    problems = []
    for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
        if not ALLOWED_VARS.match(var):
            problems.append(("variable:%s" % var, "the variable %s" % var))
    if "$(" in cmd or "`" in cmd:
        problems.append(("substitution", "a command substitution"))
    if re.search(r"(^|\s|/)[^\s]*[*?][^\s]*", cmd):
        problems.append(("wildcard", "a wildcard"))
    if INLINE_PROGRAM_RE.search(cmd):
        problems.append(("inline-program", "an inline program"))
    return problems


def _plugin_files(piece, one_argument):
    """The files of the plugin that a command names."""
    root = "${CLAUDE_PLUGIN_ROOT}/"
    if one_argument and piece.startswith(root):
        rest = piece[len(root):]
        # An exec-form argument is one path, spaces and all, when it ends like a folder or a script.
        if "${" not in rest and (rest.endswith("/") or os.path.splitext(rest)[1].lower() in SCRIPT_EXT):
            return [rest]
    return re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", piece)


@rule("B03", "Command path can't be followed", "block", SRC_CHECKLIST,
      "Write each path in a hook or server command in full from ${CLAUDE_PLUGIN_ROOT}, with no other variable, "
      "no $( ) or backticks, no wildcard and no inline program such as python3 -c.")
def command_paths(ctx):
    for src, cmd, origin, parts in declared_commands(ctx):
        # An exec-form hook keeps the id it had when only its command was read.
        alone = {code for code, _ in _path_problems(parts[0])} if parts else set()
        for code, p in _path_problems(cmd):
            key = redact(parts[0] if code in alone else cmd)
            if origin:
                # Held, not blocked: the checklist row names hook and server commands, and the MCP page's own
                # headersHelper example uses a substitution.
                yield found("%s:%s:%s" % (origin, code, key), "%s %s command uses %s, which the checklist "
                            "refuses in hook and server commands: %s" % (src, origin, p, redact(cmd)[:120]), src,
                            "hold", basis=inferred_for(origin))
            else:
                yield found("%s:%s" % (code, key), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)


@rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
      "Keep every file a hook, server or script uses inside the plugin folder, and don't climb out with ..")
def climbs_out(ctx):
    pat = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/(\.\./|[^\s\"']*/\.\./\.\./)")
    for where, text, tag in run_sources(ctx):
        if pat.search(text):
            yield found(tag, "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0],
                        basis=inferred_for(tag))


@rule("B05", "MCP server configuration", "block", SRC_CHECKLIST,
      "Make .mcp.json valid JSON. Give each remote server a type of http, sse or ws and a url that is https://, "
      "wss://, a ${user_config.KEY} reference or \"\". Give each local server a command.", applies=has_servers)
def mcp_config(ctx):
    if ctx.exists(".mcp.json") and ctx.required(".mcp.json") is not None:
        value, err = ctx.json_file(".mcp.json")
        if err is not None:
            yield found("unparsed", ".mcp.json can't be parsed: %s" % err, ".mcp.json")
            return
    for src, name, cfg in mcp_servers(ctx):
        if not isinstance(cfg, dict):
            yield found("not-object:%s" % name, "server %s is not an object" % name, src)
            continue
        if "bundle" in cfg:
            continue
        if cfg.get("type") == "sdk":
            yield found("sdk:%s" % name, 'server %s has type "sdk", which only an SDK host application can register; '
                        "a plugin cannot declare it and Claude Code skips it" % name, src,
                        basis=Basis(SRC_MCP, None, "high"))
            continue
        if "command" in cfg:
            continue
        url = cfg.get("url")
        if url is None:
            yield found("no-command-or-url:%s" % name, "server %s has neither command nor url" % name, src)
            continue
        if cfg.get("type") == "streamable-http":
            yield found("type:%s" % name, "server %s has type streamable-http, which Claude Code accepts as another name "
                        "for http; the checklist lists only http, sse and ws, so write http" % name, src,
                        basis=Basis(SRC_CHECKLIST, None, "medium"))
        elif cfg.get("type") not in ("http", "sse", "ws"):
            yield found("type:%s" % name, "server %s needs a type of http, sse or ws" % name, src)
        if not (url == "" or str(url).startswith(("https://", "wss://"))
                or re.fullmatch(r"\$\{user_config\.[A-Za-z0-9_]+\}", str(url))):
            yield found("url:%s" % name, "MCP server URL is not https: %s uses %s" % (name, redact(str(url))[:80]), src)


@rule("B06", "Bundled MCP server not inspected", "hold", SRC_CHECKLIST,
      "Declare the server with command and args, or with url, instead of a .mcpb or .dxt bundle.",
      applies=has_servers)
def bundles(ctx):
    for src, name, cfg in mcp_servers(ctx):
        if isinstance(cfg, dict) and "bundle" in cfg:
            if str(cfg["bundle"]).startswith(("http://", "https://")):
                yield found("bundle:%s" % name, "server bundle %s is fetched from a URL" % cfg["bundle"], src, "block")
            else:
                yield found("bundle:%s" % name, "server bundle %s" % cfg["bundle"], src)


@rule("B07", "MCP server command wasn't read", "hold", SRC_CHECKLIST,
      "Start the server by running a file in the plugin with plain arguments, such as "
      "node ${CLAUDE_PLUGIN_ROOT}/server.js, not through a shell or npm run.", applies=has_servers)
def server_through_shell(ctx):
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if not cmd:
            continue
        first = os.path.basename(str(cfg.get("command")))
        args = server_args(cfg)
        if first in ("sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "pwsh") or \
                (first in ("npm", "yarn", "pnpm", "bun") and args[:1] == ["run"]):
            yield found("shell:%s" % name, "server %s starts through %s" % (name, " ".join([first] + args[:1])), src)


@rule("B08", "Scripts the validator couldn't follow", "hold", SRC_CHECKLIST,
      "Keep the logic a hook or server runs in plain shell scripts that name each path as "
      "${CLAUDE_PLUGIN_ROOT}/<file>, with no launchers, installs or other variables inside them.")
def not_followed(ctx):
    for src, cmd, origin, parts in declared_commands(ctx):
        # Finding keys of hook and server commands are as they were; the others carry where they came from.
        tag = origin + ":" if origin else ""
        basis = inferred_for(origin)
        files = [f for piece in parts or [cmd] for f in _plugin_files(piece, parts is not None)]
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if f.endswith("/"):
                yield found("%sfolder:%s" % (tag, f), "%s passes a whole folder (%s) to a program" % (src, f), src,
                            basis=basis)
            elif ext not in SHELL_EXT:
                yield found("%snot-shell:%s" % (tag, f), "%s runs %s, which isn't a shell script" % (src, f), src,
                            basis=basis)
            else:
                if ctx.required(posixpath.normpath(f)) is None:
                    continue
                text = ctx.text(posixpath.normpath(f))
                if text is None:
                    continue
                body = _code_lines(text)
                if LAUNCHER_RE.search(body) or INSTALL_RE.search(body):
                    yield found(tag + "launcher-inside", "%s runs a launcher or install" % f, f, basis=basis)
                elif re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/[^\s\"']+", body):
                    yield found(tag + "calls-a-file", "%s runs another file in the plugin" % f, f, basis=basis)
