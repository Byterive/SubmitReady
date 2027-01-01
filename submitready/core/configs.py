"""The configuration files a plugin loads, and what is wrong with them. Standard library only.

Looks at hooks/hooks.json, .mcp.json, .lsp.json and whatever plugin.json names under hooks,
mcpServers and lspServers. Each problem is found once, however many rules depend on the file.
Skills, commands, agents and other component paths are not looked at here.
"""
import posixpath
import re

from . import layout

MANIFEST = ".claude-plugin/plugin.json"
KEYS = ("hooks", "mcpServers", "lspServers")
DEFAULTS = {"hooks": "hooks/hooks.json", "mcpServers": ".mcp.json", "lspServers": ".lsp.json"}
BUNDLES = (".mcpb", ".dxt")


class Problem:
    def __init__(self, key, path, state, reason, report):
        self.keys = {key}
        self.path = path
        self.state = state  # missing, unreadable, unsupported, excluded or invalid
        self.reason = reason
        self.report = report  # False when another rule already reports it


def normalize(value):
    """A manifest path as the plugin's file list spells it, or None if it leaves the plugin."""
    path = posixpath.normpath(value.replace("\\", "/"))
    if path.startswith("/") or path == ".." or path.startswith("../") or re.match(r"^[A-Za-z]:", path):
        return None
    return path


def _events_error(events):
    for groups in events.values():
        if not isinstance(groups, list):
            return "has a hook event whose value is not a list"
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                return "has a hook group without a hooks list"
            if not all(isinstance(h, dict) for h in group["hooks"]):
                return "has a hook that is not an object"
    return None


def shape_error(key, value):
    """What is wrong with the shape of a configuration file's content, or None."""
    if not isinstance(value, dict):
        return "is not a JSON object"
    if key == "hooks":
        events = value.get("hooks")
        if not isinstance(events, dict):
            if isinstance(value.get("modules"), list):
                return None
            return "has no hooks object"
        return _events_error(events)
    if key == "mcpServers" and not isinstance(value.get("mcpServers", value), dict):
        return "has an mcpServers value that is not an object"
    return None


class _Finder:
    def __init__(self, ctx):
        self.ctx = ctx
        self.found = {}

    def add(self, key, path, state, reason, report):
        if path in self.found:
            self.found[path].keys.add(key)
        else:
            self.found[path] = Problem(key, path, state, reason, report)

    def read(self, key, path, is_default):
        """Check one configuration file."""
        ctx = self.ctx
        data = ctx.data(path)
        if data is None:
            state = ctx.state(path)
            # Environment files, links and unreadable files are reported elsewhere.
            report = state == "missing"
            if state == "missing":
                reason = "is not in the plugin folder, or git ignores it"
                ctx.problem(path, state, reason)
            else:
                reason = "could not be inspected (%s)" % state
            self.add(key, path, state, reason, report)
            return
        value, error = ctx.json_file(path)
        # hooks.json has its own rule, B18, and .mcp.json has B05.
        own_rule = is_default and key in ("hooks", "mcpServers")
        if error is not None:
            reason = "is not valid JSON: %s" % error
            ctx.problem(path, "invalid", reason)
            self.add(key, path, "invalid", reason, not own_rule)
            return
        error = shape_error(key, value)
        if error is not None:
            top_level = not isinstance(value, dict) or (key == "hooks" and not isinstance(value.get("hooks"), dict))
            ctx.problem(path, "invalid", error)
            self.add(key, path, "invalid", error, not (is_default and key == "hooks" and top_level))

    def item(self, key, item):
        """One entry of a manifest key: a path or an inline object."""
        if isinstance(item, dict):
            error = None
            if key == "hooks":
                events = item.get("hooks", item)
                error = _events_error(events) if isinstance(events, dict) else "has no hooks object"
            if error:
                self.add(key, MANIFEST, "invalid", "%s %s" % (key, error), True)
            return
        if not isinstance(item, str):
            self.add(key, MANIFEST, "invalid", "%s has a value of the wrong type" % key, True)
            return
        if key == "mcpServers" and item.lower().endswith(BUNDLES):
            return  # a bundle; B06 reports it
        path = normalize(item)
        if path is None:
            # L21 reports the path; the rules that depend on the file have still not seen it.
            self.add(key, item, "unsupported", "is outside the plugin folder", False)
            return
        if path == DEFAULTS[key] and self.ctx.exists(path):
            return
        if layout.env_kind(path):
            self.add(key, path, "excluded", "is an environment file, which is never opened", False)
        elif not path.lower().endswith(".json"):
            self.add(key, path, "unsupported", "is not a .json file, so it was not read", True)
        else:
            self.read(key, path, False)

    def all(self):
        for key, path in DEFAULTS.items():
            if self.ctx.exists(path):
                self.read(key, path, True)
        manifest = self.ctx.manifest or {}
        for key in KEYS:
            raw = manifest.get(key)
            if raw is None:
                continue
            for item in raw if isinstance(raw, list) else [raw]:
                self.item(key, item)
        return list(self.found.values())


def problems(ctx):
    """Every configuration problem in the plugin."""
    ctx.manifest  # the running rule depends on plugin.json, whether or not the result is cached
    if "config_problems" not in ctx.cache:
        # mark() then charges each problem to the rules that depend on that kind of file.
        ctx.cache["config_problems"] = ctx.quietly(_Finder(ctx).all)
    return ctx.cache["config_problems"]


def mark(ctx, key):
    """Tell the engine that the running rule could not see all of this kind of configuration."""
    for p in problems(ctx):
        if key in p.keys:
            ctx.incomplete("%s %s" % (p.path, p.reason))
