"""What Claude Code itself will not load or run (L35, L36, B26, B27).

These are runtime failures read from the Claude Code documentation, not restrictions of the plugin
directory: the checklist says nothing about them.
"""
from ..core import configs, layout
from ..core.engine import SRC_HOOKS, SRC_LOADING, SRC_MANIFEST, SRC_MCP, found, rule
from ..core.evidence import Basis
from ..core.redact import redact
from .readers import (declared_paths, has_servers, helper_commands, hook_entries, hook_type, mcp_servers,
                      monitor_commands)

MANIFEST = ".claude-plugin/plugin.json"
# The names the MCP page gives. It says "including", so there may be others.
RESERVED_SERVER_NAMES = ("workspace", "claude-in-chrome", "computer-use", "Claude Preview", "Claude Browser")
OPTION = "${" + "user_config."


def _present(ctx, rel):
    """Is there a file or folder at rel, or something that keeps it from being looked at?"""
    if rel == "." or ctx.exists(rel) or any(f.startswith(rel + "/") for f in ctx.files):
        return True
    # Behind a link or a submodule: L09 reports those, and what is behind them was not read.
    held = set(ctx.layout.links) | set(ctx.layout.submodules)
    if any(h.startswith(rel + "/") for h in held):
        return True
    parts = rel.split("/")
    return any("/".join(parts[:i]) in held for i in range(1, len(parts) + 1))


@rule("L35", "Component path not found", "block", SRC_MANIFEST,
      "Add the file or folder, or take the path out of plugin.json. A default folder you have not named need not exist.")
def missing_paths(ctx):
    for field, path in declared_paths(ctx):
        # A path that climbs out or is absolute is L21's; a web address is not a file.
        if "://" in path or ".." in path.replace("\\", "/").split("/"):
            continue
        rel = configs.normalize(path)
        if rel is None or layout.env_kind(rel) or _present(ctx, rel):
            continue
        yield found("missing:%s:%s" % (field, path), "%s names %s, which is not in the plugin folder, or git ignores "
                    "it; Claude Code does not load it" % (field, path), MANIFEST)


@rule("L36", "Backslash in a component path", "warning", SRC_LOADING,
      "Write component paths with forward slashes, such as ./commands/deploy.md.")
def backslashes(ctx):
    for field, path in declared_paths(ctx):
        if "\\" in path and "://" not in path:
            yield found("backslash:%s:%s" % (field, path), "%s path %s holds a backslash: Claude Code rejects it on "
                        "macOS and Linux, so the component loads on Windows only; what the directory does with it is "
                        "not documented" % (field, path), MANIFEST)


@rule("B26", "Reserved MCP server name", "warning", SRC_MCP, "Give the server another name.", applies=has_servers)
def reserved_names(ctx):
    for src, name, cfg in mcp_servers(ctx):
        if name in RESERVED_SERVER_NAMES:
            yield found("name:%s" % name, "server %s has a name Claude Code keeps for a built-in server; it skips a "
                        "configured server with such a name, and the page does not say whether a plugin's server is "
                        "treated the same" % name, src, basis=Basis(SRC_MCP, "inferred", "low"))


@rule("B27", "Option value in a command Claude Code will not fill in", "block", SRC_MANIFEST,
      "Keep ${user_config.*} out of shell-form hook, headersHelper and monitor commands. A hook can take it once "
      "it has args (exec form). For a server, put it in headers or have the helper script read a config file. A "
      "monitor script has to get the value on its own.")
def options_in_commands(ctx):
    for src, event, h in hook_entries(ctx):
        # With args the hook is exec form, where Claude Code does fill the value in.
        if hook_type(h) == "command" and h.get("args") is None and OPTION in str(h.get("command", "")):
            command = redact(str(h["command"]))[:80]
            yield found("hook:%s:%s" % (event, command), "%s hook has no args and its command uses an option value; "
                        "Claude Code fails the hook instead of running it: %s" % (event, command), src,
                        basis=Basis(SRC_HOOKS, None, "high"))
    for src, name, command in helper_commands(ctx):
        if OPTION in command:
            yield found("helper:%s" % redact(name), "headersHelper of server %s uses an option value, which is never "
                        "filled in there: Claude Code refuses the server, or hands the text to the shell as it is"
                        % redact(name), src, basis=Basis(SRC_MCP, None, "high"))
    for src, name, command in monitor_commands(ctx):
        if OPTION in command:
            yield found("monitor:%s" % redact(name), "monitor %s uses an option value in its command; Claude Code "
                        "fails the monitor instead of running it" % redact(name), src)
