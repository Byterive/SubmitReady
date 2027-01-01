"""Rules about what the checker could or would not open. Standard library only.

Both are SubmitReady's own rules, not the directory's.
"""
from ..core import configs
from ..core import layout
from ..core.engine import SRC_HOUSE, found, rule


@rule("L31", "Environment file", "hold", SRC_HOUSE,
      "Keep environment files out of the plugin: add them to .gitignore, remove them from the repository, and "
      "revoke any secret that was committed. Check a template by hand: it should hold placeholders only. "
      "SubmitReady never opens or copies either kind.")
def environment_files(ctx):
    for rel in ctx.files:
        kind = layout.env_kind(rel)
        if kind == "secret":
            yield found("secret", "an environment file; it was not opened, so check it yourself", layout.env_root(rel))
        elif kind == "template":
            yield found("template", "a template environment file, not opened; check that it holds placeholders only",
                        rel, "warning")


@rule("L32", "Configuration file can't be used", "hold", SRC_HOUSE,
      "Put valid JSON, in the shape the plugins reference gives, at the path plugin.json names, or remove the "
      "entry. The checks that depend on the file were not run.")
def broken_configuration(ctx):
    for p in configs.problems(ctx):
        if p.state == "unreadable":
            ctx.incomplete("%s %s" % (p.path, p.reason))
        if p.report:
            yield found(p.state, "%s %s" % (p.path, p.reason), p.path)
