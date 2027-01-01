"""Shared helpers for the submitready tests: build dummy plugins in temporary folders."""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
for _path in (SCRIPTS, ROOT):  # scripts/ for "import preflight"
    if _path not in sys.path:
        sys.path.insert(0, _path)
sys.dont_write_bytecode = True

try:
    from submitready.core import engine  # noqa: E402
except ImportError:  # the layout phase has no engine yet
    engine = None

# Words that SubmitReady itself looks for are put together at run time, so the test files
# don't trip the plugin's own check (and the directory's) with fixture text.
PLUGIN_ROOT = "${CLAUDE_" + "PLUGIN_ROOT}"
NPX = "np" + "x"
UVX = "uv" + "x"
PIP_INSTALL = "pip" + " install"
GIT_CLONE = "git" + " clone"
ENV_TOKEN = "$" + "GITHUB_TOKEN"
ENV_TOKEN_BRACES = "${" + "GITHUB_TOKEN}"

GOOD_README = ("This dummy plugin exists only for the submitready tests. It gives Claude a short skill about "
               "writing release notes, keeps every file small and plain, runs nothing on its own, sends nothing "
               "anywhere, and has a licence, an icon and a manifest with a name, a version and an author.\n")


def png(width, height, color=(10, 20, 30)):
    raw = b"".join(b"\0" + bytes(color) * width for _ in range(height))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def good_manifest(**extra):
    m = {
        "name": "release-notes-helper-dummy",
        "displayName": "Release Notes Dummy",
        "version": "1.0.0",
        "description": "A dummy plugin for tests.",
        "author": {"name": "Byterive", "url": "https://byterive.com"},
        "license": "MIT",
        "icon": "./assets/icon.png",
    }
    m.update(extra)
    return m


GOOD_SKILL = "---\nname: release-notes\ndescription: Write release notes from a list of changes.\n---\n\nWrite them.\n"


def write_plugin(base, files=None, manifest="default", readme=GOOD_README, licence=True, icon=True, skill=True):
    """Create a plugin folder under base and return its path. files maps relative path -> str or bytes."""
    root = os.path.join(base, "plugin")
    os.makedirs(os.path.join(root, ".claude-plugin"))
    if manifest == "default":
        manifest = good_manifest()
    if manifest is not None:
        data = manifest if isinstance(manifest, (str, bytes)) else json.dumps(manifest, indent=2)
        put(root, ".claude-plugin/plugin.json", data)
    if readme is not None:
        put(root, "README.md", readme)
    if licence:
        put(root, "LICENSE", "MIT License\n\nCopyright (c) 2026 Dummy\n")
    if icon:
        put(root, "assets/icon.png", png(64, 64))
    if skill:
        put(root, "skills/release-notes/SKILL.md", GOOD_SKILL)
    for rel, data in (files or {}).items():
        put(root, rel, data)
    return root


def put(root, rel, data):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    kwargs = {} if isinstance(data, bytes) else {"encoding": "utf-8", "newline": "\n"}
    with open(path, mode, **kwargs) as fh:
        fh.write(data)
    return path


def git_init(root):
    subprocess.run(["git", "init", "-q", root], check=True)
    subprocess.run(["git", "-C", root, "add", "-A"], check=True)


def has_git():
    return shutil.which("git") is not None


def snapshot(root):
    """Map of every path under root to its bytes (or link target), for checking nothing changed."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in dirnames + filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                out[rel] = ("link", os.readlink(full))
            elif os.path.isfile(full):
                with open(full, "rb") as fh:
                    out[rel] = ("file", fh.read(), os.stat(full).st_mode)
            else:
                out[rel] = ("dir",)
    return out


class PluginTest(unittest.TestCase):
    """Base class: a fresh temporary folder per test, and helpers to run the rules."""

    def setUp(self):
        try:
            import preflight
        except ImportError:  # the layout phase has no rules yet
            preflight = None
        if preflight is not None:
            preflight.load_rules()
        self.tmp = tempfile.mkdtemp(prefix="submitready-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def plugin(self, **kwargs):
        return write_plugin(self.tmp, **kwargs)

    def run_rules(self, root, verified=False):
        return engine.run(root, engine.Options(verified=verified))

    def findings(self, root, rule_id=None, verified=False):
        res = self.run_rules(root, verified)
        return [f for f in res.findings if rule_id is None or f.rule.id == rule_id]

    def assertRule(self, root, rule_id, severity=None, contains=None, verified=False, count=None):
        found = self.findings(root, rule_id, verified)
        if severity:
            found = [f for f in found if f.severity == severity]
        if contains:
            found = [f for f in found if contains in f.detail]
        if count is not None:
            self.assertEqual(len(found), count, [(f.rule.id, f.severity, f.detail) for f in self.findings(root)])
        else:
            self.assertTrue(found, "no %s finding; got %s" % (rule_id, [(f.rule.id, f.severity, f.detail)
                                                                      for f in self.findings(root, verified=verified)]))
        return found

    def assertNoRule(self, root, rule_id, verified=False):
        found = self.findings(root, rule_id, verified)
        self.assertEqual(found, [], [(f.rule.id, f.severity, f.detail) for f in found])
