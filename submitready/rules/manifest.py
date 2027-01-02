"""README, licence and plugin.json rules (L15-L23)."""
import os
import re
import unicodedata

from ..core import images
from ..core.configs import BUNDLES
from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, found, rule, strip_blocks
from ..core.evidence import Basis
from .readers import declared_paths
from .common import (COMPONENT_KEYS, KNOWN_KEYS, LICENSE_NAMES, LISTING_URLS, README_NAMES, _ext, _norm_key, _paths,
                     _top_name)

MIN_README_WORDS = 40
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")


RESERVED_WHOLE = {"claude", "anthropic", "anthropics", "claude-code", "claude-mods",
                  "official", "plugin", "mcp", "test"}


RESERVED_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")


GENERIC_WORDS = {"test", "tests", "plugin", "plugins", "tool", "tools", "demo", "example",
                 "sample", "my", "helper", "helpers", "util", "utils", "skill", "skills",
                 "kit", "starter", "mcp", "server", "app", "new", "hello", "world",
                 "basic", "simple", "official", "default", "dev", "temp"}


INVISIBLE = set("\u00ad\u061c\u180e\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
                "\u2060\u2061\u2062\u2063\u2064\u2066\u2067\u2068\u2069\ufeff")


# Comments, HTML tags, link and image addresses and bare addresses: text a reader does not see as prose.
HIDDEN = re.compile(r"<!--.*?-->|<[^>\n]*>|(?<=\])\([^)\n]*\)|https?://\S+", re.S)
UNSPACED = re.compile("[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")


LIST_ITEM = re.compile(r"^( *)([-+*]|\d{1,9}[.)])( +|$)")
QUOTE = re.compile(r"^( *)> ?")
# A backtick fence takes no backtick after it: three of them mid-sentence are a code span.
FENCE = re.compile(r"^ *(`{3,}(?=[^`]*$)|~{3,})")
MAX_QUOTES = 16  # deeper nesting is read as it stands, so a file of ">" can't exhaust the stack
RULE_LINE = re.compile(r"^ {0,3}(#{1,6}( |$)|([-*_])( *\3){2,} *$|=+ *$)")  # a heading or a thematic break


def without_indented_code(md):
    """Markdown without its indented code blocks: four columns past the text it sits in, and not inside a
    paragraph. The paragraphs and items of a list are indented too, and stay. A block quote is read by what
    it holds, so its quoted text stays and its quoted code goes."""
    return _prose(md.split("\n"), 0)[0]


def _closing(lines, start, fence):
    """The index of the line that closes a fence opened at start, or None."""
    end = re.compile(r"^ *%s{%d,} *$" % (fence[0], len(fence)))
    return next((i for i in range(start + 1, len(lines)) if end.match(lines[i].expandtabs(4).rstrip())), None)


def _prose(lines, depth):
    """(text without code blocks and quote markers, whether a paragraph is still open at the end)."""
    kept, quotes, lists, paragraph = [], [], [], False  # lists: the content column of each open list item
    unclosed = {}  # fence character -> the shortest fence found to have no closing line
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        wide = line.expandtabs(4).rstrip("\r")
        if not wide.strip():
            kept.append(line)
            paragraph = False
            continue
        indent = len(wide) - len(wide.lstrip(" "))
        item = LIST_ITEM.match(wide)
        quote = QUOTE.match(wide)
        if not paragraph or item or quote:
            while lists and indent < lists[-1]:
                lists.pop()
        base = lists[-1] if lists else 0
        if not paragraph and indent >= base + 4:
            continue  # code
        if quote and indent < base + 4 and depth < MAX_QUOTES:
            held = [wide[quote.end():]]
            while i < len(lines):
                more = QUOTE.match(lines[i].expandtabs(4))
                if not more or more.end(1) >= base + 4:
                    break
                held.append(lines[i].expandtabs(4)[more.end():])
                i += 1
            text, paragraph = _prose(held, depth + 1)
            quotes.append(text)
            kept.append("")  # an open paragraph takes the next line too, indented or not
            continue
        fence = FENCE.match(wide)
        if fence and indent < base + 4:
            mark = fence.group(1)
            end = None if len(mark) >= unclosed.get(mark[0], len(mark) + 1) else _closing(lines, i - 1, mark)
            if end is not None:
                i = end + 1
                paragraph = False
                continue
            unclosed[mark[0]] = min(len(mark), unclosed.get(mark[0], len(mark)))
            if depth:
                break  # an open fence in a quote runs to the end of the quote
        kept.append(line)
        if RULE_LINE.match(wide[base:] if indent >= base else wide):
            paragraph = False
        elif item and indent < base + 4:
            gap = len(item.group(3))
            lists.append(len(item.group(1)) + len(item.group(2)) + (gap if 1 <= gap <= 4 else 1))
            paragraph = bool(wide[item.end():].strip())
        else:
            paragraph = True
    return "\n".join(kept + quotes), paragraph


def _count(text):
    return len(re.findall(r"[^\W_][\w'\-]*", text))


@rule("L15", "README missing or too short", "block", SRC_CHECKLIST,
      "Add README.md to the plugin folder with at least 40 words outside code blocks.")
def readme(ctx):
    name = _top_name(ctx, README_NAMES)
    if name is None:
        yield found("missing", "README missing")
        return
    if ctx.data(name) is None and ctx.state(name) == "unreadable":
        return
    text = ctx.text(name) or ""
    fenced = strip_blocks(text)
    # Quotes are taken apart first, so a fence left open in one can't pair with a fence outside it.
    prose = strip_blocks(without_indented_code(text))
    words = _count(prose)
    if words >= MIN_README_WORDS:
        visible = _count(HIDDEN.sub(" ", prose))
        if visible < MIN_README_WORDS:
            yield found("mostly-hidden", "README has %d words outside code blocks, but only %d once comments and link "
                        "addresses are left out" % (words, visible), name, severity="warning",
                        basis=Basis(SRC_CHECKLIST, "inferred", "low"))
        return
    unspaced = len(UNSPACED.findall(prose))
    if words + unspaced // 2 >= MIN_README_WORDS:
        # Japanese and Chinese are written without spaces. How the directory counts them is not documented.
        yield found("unspaced", "README has %d spaced words and %d Japanese or Chinese characters; the checklist does "
                    "not say how these are counted" % (words, unspaced), name, severity="hold",
                    basis=Basis(SRC_CHECKLIST, "inferred", "low"))
        return
    if _count(fenced) >= MIN_README_WORDS:
        yield found("too-short-without-indented", "README has %d words outside code blocks and needs %d; the rest are "
                    "in indented or quoted code blocks. How the directory counts those is not documented" % (words,
                    MIN_README_WORDS), name, basis=Basis(SRC_CHECKLIST, "inferred", "medium"))
        return
    yield found("too-short", "README has %d words outside code blocks; it needs %d" % (words, MIN_README_WORDS), name)


@rule("L16", "License missing", "block", SRC_CHECKLIST,
      "Add a LICENSE file to the plugin folder, or set license in plugin.json to an SPDX id such as MIT.")
def licence(ctx):
    m = ctx.manifest or {}
    if not m.get("license") and _top_name(ctx, LICENSE_NAMES) is None:
        yield found("missing", "no LICENSE file and no license in plugin.json")


@rule("L17", "Listing icon", "warning", SRC_MANIFEST,
      "Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png (icon.jpg for a JPEG). Sources "
      "disagree on whether plugin.json should also set \"icon\", so decide that by hand: the fixed copy copies a "
      "square image there and leaves the field as it is.")
def icon(ctx):
    m = ctx.manifest
    if m is None:
        return
    value = m.get("icon")
    if not value:
        # The directory picks up this file without an icon field.
        for rel in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
            if rel in ctx.files:
                if ctx.data(rel) is None and ctx.state(rel) == "unreadable":
                    return
                dims = images.size(ctx.data(rel) or b"")
                if not dims:
                    yield found("not-an-image", "icon %s is not an image we can read" % rel, rel)
                elif dims[0] != dims[1]:
                    yield found("not-square", "icon is %d by %d pixels; make it square (%s)"
                                % (dims[0], dims[1], SRC_HOUSE), rel, basis=SRC_HOUSE)
                return
        yield found("no-icon", "plugin.json has no icon, so the listing has none; earlier Byterive submissions were "
                    "sent back for this", ".claude-plugin/plugin.json", basis=SRC_HOUSE)
        return
    if not isinstance(value, str):
        yield found("not-a-string", "icon must be a path string", ".claude-plugin/plugin.json", "block",
                    basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if ".." in value.split("/"):
        yield found("climbs-out", "Path climbs out of the plugin: icon %s" % value, ".claude-plugin/plugin.json",
                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if not value.startswith("./"):
        yield found("no-dot-slash", "icon path %s must start with ./" % value, ".claude-plugin/plugin.json", "block",
                    basis=Basis(SRC_MANIFEST, "inferred"))
        return
    rel = value[2:]
    if rel not in ctx.files:
        yield found("not-in-folder", "icon %s is not in the plugin folder" % value, ".claude-plugin/plugin.json",
                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if _ext(rel) == ".svg":
        yield found("svg", "icon is an SVG; a square PNG shows the same everywhere", rel, "note", basis=SRC_HOUSE)
        return
    if rel not in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
        yield found("other-location", "icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a "
                    "JPEG)" % rel, rel, "note", basis=SRC_VALIDATE)
    data = ctx.data(rel)
    if data is None and ctx.state(rel) == "unreadable":
        return
    dims = images.size(data or b"")
    if not dims:
        yield found("not-an-image", "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel)
    elif dims[0] != dims[1]:
        yield found("not-square", "icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
                    basis=SRC_HOUSE)


@rule("L18", "Plugin name", "block", SRC_CHECKLIST,
      "Build the name from your own product name in lowercase letters, digits and hyphens, up to 64 "
      "characters. Don't use claude, anthropic, official, plugin, mcp or test as the whole name or as a prefix.")
def name_rules(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    name = m.get("name")
    if not isinstance(name, str) or not name:
        yield found("no-name", "plugin.json has no name", where)
        return
    if any(ord(c) > 127 for c in name):
        yield found("non-ascii", "Non-ASCII identifier: %r" % name, where)
        return
    if not NAME_RE.match(name):
        yield found("pattern", "%r breaks the pattern of lowercase letters, digits and hyphens" % name, where, "warning")
    low = re.sub(r"[-_.\s]+", "-", name.lower()).strip("-")
    words = low.split("-")
    if low in RESERVED_WHOLE or low.startswith(RESERVED_PREFIXES):
        yield found("reserved", "Name is taken: %s is reserved for Anthropic" % name, where)
    elif "official" in words and ({"claude", "anthropic", "anthropics"} & set(words)):
        yield found("official", "Name is taken: %s puts official beside claude or anthropic" % name, where)
    elif {"claude", "anthropic", "anthropics"} & set(words):
        yield found("reads-as-anthropic", "%s reads as one of Anthropic's own plugins" % name, where, "warning",
                    basis=SRC_MANIFEST)
    elif all(w in GENERIC_WORDS for w in words):
        yield found("generic", "Name may be confused with an existing listing: %s is only generic words" % name, where,
                    "hold")


# Unicode names that start with a word which is not a writing system of its own.
EAST_ASIAN = {"CJK": "Han", "IDEOGRAPHIC": "Han", "HIRAGANA": "Kana", "KATAKANA": "Kana",
              "KATAKANA-HIRAGANA": "Kana", "HANGUL": "Hangul", "BOPOMOFO": "Bopomofo"}
COMMON_NAMES = {"MODIFIER", "FEMININE", "MASCULINE", "MICRO", "VERTICAL", "COMBINING"}
# Writing systems that one language writes together.
TOGETHER = ({"Han", "Kana"}, {"Han", "Hangul"}, {"Han", "Bopomofo"})


def _scripts(text):
    seen = set()
    for ch in text:
        if not ch.isalpha():
            continue
        try:
            words = unicodedata.name(ch).split(" ")
        except ValueError:
            seen.add("UNKNOWN")
            continue
        # Halfwidth kana and hangul are the same system. Fullwidth Latin stays apart: it imitates ASCII.
        if words[0] == "HALFWIDTH":
            words = words[1:]
        if words[0] not in COMMON_NAMES:
            seen.add(EAST_ASIAN.get(words[0], words[0]))
    return seen


def _one_system(scripts):
    return len(scripts) <= 1 or any(scripts <= group for group in TOGETHER)


@rule("L19", "Look-alike or invisible characters", "block", SRC_CHECKLIST,
      "Write displayName and author.name in one writing system, and delete invisible characters.")
def lookalikes(ctx):
    m = ctx.manifest
    if m is None:
        return
    author = m.get("author")
    values = [("displayName", m.get("displayName"))]
    if isinstance(author, dict):
        values.append(("author.name", author.get("name")))
    for field, value in values:
        if not isinstance(value, str):
            continue
        hidden = [c for c in value if c in INVISIBLE or unicodedata.category(c) == "Cf"]
        if hidden:
            yield found("invisible:%s" % field, "%s has invisible characters (%s)"
                        % (field, ", ".join("U+%04X" % ord(c) for c in hidden)), ".claude-plugin/plugin.json")
        scripts = _scripts(value)
        if _one_system(scripts):
            continue
        east = scripts & set(EAST_ASIAN.values())
        rest = scripts - east - {"LATIN", "FULLWIDTH"}
        named = ", ".join(sorted(scripts))
        # Fullwidth beside ordinary Latin imitates it, whatever else is in the name.
        if east and not rest and _one_system(east) and not {"LATIN", "FULLWIDTH"} <= scripts:
            # A Latin name beside a Japanese, Chinese or Korean one: two systems, but not look-alike letters.
            yield found("mixed-latin:%s" % field, "%s writes Latin beside another writing system: %s" % (field, named),
                        ".claude-plugin/plugin.json", "warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
        else:
            yield found("mixed-scripts:%s" % field, "%s mixes writing systems: %s" % (field, named),
                        ".claude-plugin/plugin.json")


@rule("L20", "Component key spelling", "block", SRC_CHECKLIST,
      "Spell component keys exactly as the plugins reference does (hooks, mcpServers, lspServers, outputStyles), "
      "at the top level of plugin.json and not inside experimental.")
def key_spelling(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    norm_components = {_norm_key(k): k for k in COMPONENT_KEYS}
    for key in m:
        if key in KNOWN_KEYS:
            continue
        right = norm_components.get(_norm_key(key))
        if right:
            yield found("misspelled:%s" % key, "%r should be spelled %r" % (key, right), where)
        elif _norm_key(key) in {_norm_key(k) for k in KNOWN_KEYS}:
            yield found("spelling:%s" % key, "%r is not spelled as the plugins reference spells it" % key, where,
                        "warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
    exp = m.get("experimental")
    if isinstance(exp, dict):
        for key in exp:
            if key in COMPONENT_KEYS or _norm_key(key) in norm_components:
                yield found("in-experimental:%s" % key, "%s is inside experimental; move it to the top level" % key, where)


@rule("L21", "Path climbs out of the plugin", "block", SRC_CHECKLIST,
      "Point every component path in plugin.json inside the plugin folder, starting with ./ and without ..")
def component_paths(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    for key, p in declared_paths(ctx):
        if key == "mcpServers" and p.startswith("https://") and p.lower().endswith(BUNDLES):
            continue  # the reference lets mcpServers name a bundle by address; B06 reports it
        # The checklist row is about the component keys; for themes and monitors the reference is the source.
        other = SRC_MANIFEST if key not in COMPONENT_KEYS else None
        if ".." in re.split(r"[\\/]", p):
            yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where,
                        basis=other)
        elif p.startswith(("/", "\\")) or os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
            yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where, basis=other)
        elif not (p.startswith("./") or p == "."):
            yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
                        basis=SRC_MANIFEST)


@rule("L22", "description, author or version not set", "warning", SRC_CHECKLIST,
      "Set description, author (with name) and version in plugin.json, and raise version with every release.")
def basics(ctx):
    m = ctx.manifest
    if m is None:
        return
    for field in ("description", "version", "author"):
        if not m.get(field):
            yield found("no-%s" % field, "plugin.json has no %s" % field, ".claude-plugin/plugin.json")


@rule("L23", "Listing link is not https", "warning", SRC_MANIFEST,
      "Set homepage, documentationUrl, supportUrl, privacyPolicyUrl and termsOfServiceUrl to https:// addresses.")
def listing_urls(ctx):
    m = ctx.manifest
    if m is None:
        return
    for field in LISTING_URLS:
        value = m.get(field)
        if value and not str(value).startswith("https://"):
            yield found("not-https:%s" % field, "%s is %s" % (field, value), ".claude-plugin/plugin.json",
                        basis=SRC_HOUSE if field == "homepage" else None)
