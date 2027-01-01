"""Constants and small helpers the rule modules share. No rules are registered here."""
import os
import re

KIB = 1024
MIB = 1024 * KIB
MAX_TEXT_FILE = 256 * KIB
MAX_ANY_FILE = 5 * MIB
SYSTEM_FILES = {".ds_store", "thumbs.db", "desktop.ini"}
SYSTEM_DIRS = {"__macosx"}
LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"
README_NAMES = ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "COPYING")


KNOWN_KEYS = {
    "$schema", "name", "displayName", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "metadata", "icon", "documentationUrl", "supportUrl",
    "privacyPolicyUrl", "termsOfServiceUrl", "defaultEnabled", "engines", "dependencies",
    "network", "userConfig", "types", "channels", "skills", "commands", "agents", "hooks",
    "mcpServers", "lspServers", "outputStyles", "workflows", "experimental",
}


COMPONENT_KEYS = ("skills", "commands", "agents", "hooks", "mcpServers", "lspServers",
                  "outputStyles", "workflows")


EXPERIMENTAL_KEYS = {"themes", "monitors", "evals"}
LISTING_URLS = ("homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl")


COMPONENT_DIRS = {"skills", "commands", "agents", "hooks", "output-styles", "workflows",
                  "monitors", "themes"}


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", key.lower())


def _ext(rel):
    return os.path.splitext(rel)[1].lower()


def _top_name(ctx, names):
    for name in names:
        if name in ctx.files:
            return name
    return None


def _paths(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            if isinstance(v, str):
                yield v


def _needs_git(ctx):
    if ctx.layout.git_unused:
        ctx.incomplete("this is a Git checkout and git could not be used")
