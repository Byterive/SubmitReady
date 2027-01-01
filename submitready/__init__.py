"""SubmitReady: checks a plugin folder before you submit it. Standard library only.

The API is in submitready.api, and its names can be taken from here too:

    import submitready
    report = submitready.check("path/to/plugin")
"""
__version__ = "0.1.0"

# Loaded on first use, so that importing this package imports nothing else.
_API = ("check", "list_rules", "versions", "report_schema", "Report", "InputError", "UnsupportedTarget", "TARGETS")


def __getattr__(name):
    if name in _API:
        from . import api
        return getattr(api, name)
    raise AttributeError("module %r has no attribute %r" % (__name__, name))
