"""Credential, disclosure and readable-code rules (B13-B17). Credentials are never printed in
full: findings show the first four characters and the length.
"""
import os
import re

from ..core import configs
from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, found, mask, rule
from ..core.evidence import Basis
from ..core.redact import SECRET_PATTERNS
from .readers import (_code_lines, helper_commands, hook_entries, inferred_for, mcp_servers, monitor_commands,
                      readme_text, script_files)

JS_EXT = {".js", ".mjs", ".cjs"}


PY_NETWORK = (
    re.compile(r"^\s*(import|from)\s+(urllib\.request|urllib3|http\.client|requests|httpx|aiohttp|socket|"
               r"ftplib|smtplib|websocket|websockets)\b", re.M),
    re.compile(r"\burllib\.request\.\w|\burlopen\s*\("),
)


JS_NETWORK = (
    re.compile(r"(?<![\w.])fetch\s*\(|\bXMLHttpRequest\b|\bnew\s+WebSocket\b|\bhttps?\.(request|get)\s*\("),
    re.compile(r"require\(\s*['\"](https?|net|axios|node-fetch|undici)['\"]\s*\)|from\s+['\"](axios|node-fetch|undici)['\"]"),
)


SHELL_NETWORK = (
    re.compile(r"(^|[;|&(]|\$\()\s*(curl|wget|nc|ncat|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\s", re.M),
)


NETWORK_BY_EXT = {".py": PY_NETWORK, ".js": JS_NETWORK, ".mjs": JS_NETWORK, ".cjs": JS_NETWORK,
                  ".ts": JS_NETWORK, ".sh": SHELL_NETWORK, ".bash": SHELL_NETWORK, ".zsh": SHELL_NETWORK,
                  ".ps1": SHELL_NETWORK, ".bat": SHELL_NETWORK, ".cmd": SHELL_NETWORK}


NETWORK_WORDS = re.compile(r"\b(network|internet|online|fetch(es|ed)?|download(s|ed)?|upload(s|ed)?|"
                           r"sends?|http|https|api|connects?|web|server|url)\b", re.I)


KNOWN_EXAMPLES = re.compile(r"EXAMPLE|0{8,}|1234567890abcdef", re.I)
GENERIC_SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|token|passwd|password|auth)\b[\"']?\s*[:=]\s*[\"']([^\"'\s]{16,})[\"']")
PLACEHOLDER = re.compile(r"(?i)\$\{|\$[A-Z_]|<|your|example|xxx|\*\*\*|changeme|placeholder|dummy|fake|test|sample|redacted")
ENV_SECRET = re.compile(r"\$\{?([A-Z][A-Z0-9_]*(TOKEN|KEY|SECRET|PASSWORD|PASSWD|PAT|CREDENTIALS?))\}?")
SENDING = re.compile(r"(?i)\b(curl|wget|authorization|bearer|headers?|fetch|requests\.|httpx|urlopen|Invoke-RestMethod)\b")
SECRET_HEADERS = re.compile(r"(?i)^(authorization|proxy-authorization|x-api-key|api-key|apikey|x-auth-token|x-token|cookie)$")


@rule("B13", "Credential in a file", "block", SRC_CHECKLIST,
      "If it is real, delete it and revoke it with its provider; a published example can stay but may be asked "
      "about. Ask for real values through a userConfig entry with sensitive: true, used as ${user_config.KEY}. "
      "The fixed copy does not remove credentials.")
def credentials(ctx):
    for rel in ctx.files:
        text = ctx.text(rel)
        if text is None:
            continue
        for label, pat in SECRET_PATTERNS:
            for m in pat.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                value = m.group(0).splitlines()[0]
                if KNOWN_EXAMPLES.search(m.group(0)):
                    yield found("example:%s" % label, "line %d has a published example %s: %s; the scan may still ask "
                                "about it" % (line, label, mask(value)), rel, "warning", line,
                                Basis(SRC_CHECKLIST, "inferred", "low"))
                else:
                    yield found("secret:%s" % label, "line %d has what looks like a %s: %s" % (line, label, mask(value)),
                                rel, line=line)
        for m in GENERIC_SECRET.finditer(text):
            value = m.group(2)
            if PLACEHOLDER.search(value) or len(set(value)) < 6:
                continue
            line = text.count("\n", 0, m.start()) + 1
            yield found("assigned:%s" % m.group(1).lower(), "line %d sets %s to what may be a real secret: %s"
                        % (line, m.group(1), mask(value)), rel, "warning", line, Basis(SRC_CHECKLIST, "inferred", "low"))
    configs.mark(ctx, "headers")
    for src, name, cfg in mcp_servers(ctx):
        headers = cfg.get("headers") if isinstance(cfg, dict) else None
        if isinstance(headers, dict):
            for key, value in headers.items():
                v = str(value)
                if SECRET_HEADERS.match(str(key)) and v and "${user_config." not in v and "${" not in v:
                    yield found("header:%s:%s" % (name, key), "Secret in MCP headers: server %s header %s is %s"
                                % (name, key, mask(v)), src)


@rule("B14", "Uses a credential from the user's machine", "hold", SRC_CHECKLIST,
      "Don't read a token from the user's environment and send it anywhere, even in a README example. "
      "Ask for it through userConfig with sensitive: true.")
def env_credentials(ctx):
    configs.mark(ctx, "headers")
    configs.mark(ctx, "env")
    for src, name, cfg in mcp_servers(ctx):
        if not isinstance(cfg, dict):
            continue
        for field in ("headers", "env"):
            values = cfg.get(field)
            if isinstance(values, dict):
                for key, value in values.items():
                    for var in re.findall(r"\$\{([^}]+)\}", str(value)):
                        if not var.startswith(("user_config.", "CLAUDE_PLUGIN_ROOT")):
                            yield found("server:%s:%s:%s:%s" % (name, field, key, var),
                                        "server %s %s %s reads ${%s}" % (name, field, key, var), src)
    for src, event, h in hook_entries(ctx):
        headers = h.get("headers")
        if h.get("type") == "http" and isinstance(headers, dict):
            for key, value in headers.items():
                if re.search(r"\$\{?[A-Z_][A-Z0-9_]*", str(value)) and "user_config." not in str(value):
                    yield found("hook-header:%s:%s" % (event, key), "%s HTTP hook sends %s from the environment"
                                % (event, key), src, "block")
    structured = {".mcp.json", ".claude-plugin/plugin.json", "hooks/hooks.json"}
    for rel in ctx.files:
        text = None if rel in structured else ctx.text(rel)
        if text is None:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            m = ENV_SECRET.search(line)
            if m and SENDING.search(line) and "user_config" not in line:
                yield found("sends:%s" % m.group(1), "line %d sends $%s" % (n, m.group(1)), rel, line=n)


def _network_hits(ctx):
    hits = []
    for rel in script_files(ctx):
        text = ctx.text(rel)
        if text is None:
            continue
        body = _code_lines(text)
        patterns = NETWORK_BY_EXT.get(os.path.splitext(rel)[1].lower(), ())
        if any(p.search(body) for p in patterns):
            hits.append(rel)
    hits = [(rel, "script") for rel in hits]
    for src, event, h in hook_entries(ctx):
        if h.get("type") == "http":
            hits.append(("%s (%s HTTP hook)" % (src, event), "hook:%s" % event))
    for kind, label, commands in (("helper", "headersHelper of server", helper_commands(ctx)),
                                  ("monitor", "monitor", monitor_commands(ctx))):
        for src, name, command in commands:
            if any(p.search(command) for p in SHELL_NETWORK):
                hits.append(("%s (%s %s)" % (src, label, name), "%s:%s" % (kind, name)))
    return hits


@rule("B15", "Network use the README doesn't mention", "warning", SRC_CHECKLIST,
      "Say in the README what each script sends or fetches and to which hosts, and list the hosts in "
      "\"network\": {\"hosts\": [...]} in plugin.json. The security scan looks for undisclosed destinations.")
def network_disclosure(ctx):
    hits = _network_hits(ctx)
    if not hits:
        return
    readme = readme_text(ctx)
    if readme is None:
        return
    hosts = ((ctx.manifest or {}).get("network") or {})
    has_hosts = isinstance(hosts, dict) and hosts.get("hosts")
    prose = re.sub(r"\S+\.[A-Za-z0-9]{1,5}\b", " ", readme)  # file names such as fetch.py don't count
    if not NETWORK_WORDS.search(prose):
        for h, tag in hits:
            yield found("undisclosed:%s" % tag, "%s uses the network and the README says nothing about it" % h,
                        h.split(" (")[0], basis=inferred_for(tag))
    elif not has_hosts:
        yield found("no-hosts", "%s use the network; plugin.json has no network.hosts list (%s)"
                    % (", ".join(h for h, _ in hits[:3]), SRC_MANIFEST), ".claude-plugin/plugin.json", "note",
                    basis=SRC_HOUSE)


@rule("B16", "Code the security scan can't read", "hold", SRC_CHECKLIST,
      "Commit readable source instead of minified, packed or compiled code.")
def unreadable_code(ctx):
    for rel in ctx.files:
        ext = os.path.splitext(rel)[1].lower()
        if ext not in JS_EXT and ext not in (".css",):
            continue
        text = ctx.text(rel)
        if text is None:
            continue
        lines = text.splitlines() or [""]
        longest = max(len(l) for l in lines)
        if rel.endswith((".min.js", ".min.mjs", ".min.css")) or longest > 1000 or \
                (len(text) > 2000 and len(text) / len(lines) > 300):
            yield found("minified", "%s looks minified (longest line %d characters)" % (rel, longest), rel)


@rule("B17", "README doesn't name what the plugin runs", "warning", SRC_CHECKLIST,
      "Give the README one line for each script, hook, server, monitor and headersHelper: what it runs, reads, "
      "writes and sends.")
def readme_disclosure(ctx):
    readme = readme_text(ctx)
    if not readme:
        return
    missing = [rel for rel in script_files(ctx)
               if rel.startswith(("scripts/", "bin/", "hooks/", "server"))
               and os.path.basename(rel) not in readme]
    if missing:
        shown = ", ".join(missing[:5]) + (" and %d more" % (len(missing) - 5) if len(missing) > 5 else "")
        yield found("scripts", "README does not name %d script%s: %s (%s)"
                    % (len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0], basis=SRC_HOUSE,
                    group=True)
    if hook_entries(ctx) and not re.search(r"(?i)\bhooks?\b", readme):
        yield found("hooks", "the plugin has hooks and the README does not mention them", "hooks/hooks.json")
    for src, name, cfg in mcp_servers(ctx):
        if name not in readme:
            yield found("server:%s" % name, "README does not mention the server %s" % name, src)
    # Naming a server or a script does not tell the reader that these commands run.
    for key, commands, words, what in (
            ("helper", helper_commands(ctx), r"(?i)headers[ _-]?helper|\bhelper (command|script)", "a headersHelper"),
            ("monitor", monitor_commands(ctx), r"(?i)\bmonitors?\b", "a monitor")):
        if commands and not re.search(words, readme):
            yield found(key, "the plugin runs %s command and the README does not mention it" % what, commands[0][0],
                        basis=Basis(SRC_CHECKLIST, "inferred", "low"))
