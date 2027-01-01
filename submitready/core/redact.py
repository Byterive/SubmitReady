"""Keep credentials out of reports and error messages. Standard library only.

The engine passes every finding, reason and message through redact(). A rule that
cuts text short calls it first, because half a token no longer matches a pattern.
"""
import re

SECRET_PATTERNS = (
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
    ("OpenAI API key", re.compile(r"\bsk-(proj-)?(?!ant-)[A-Za-z0-9_\-]{32,}")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{10,}")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("private key", re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"
                               r"(\\n|\r?\n)[A-Za-z0-9+/=\r\n]{40,}")),
)
# Values that have no fixed shape, found by what stands before them. Group 2 is the value.
_CONTEXT = (
    re.compile(r"(?i)((?:api[_-]?key|access[_-]?key|secret|token|passwd|password|auth|signature)[\"']?\s*[=:]\s*[\"']?)"
               r"([^\s\"'&$<>{}]{8,})"),
    re.compile(r"(?i)(\b(?:bearer|basic)\s+)([A-Za-z0-9._~+/=\-]{12,})"),
    re.compile(r"(://[^/\s:@\"']*:)([^/\s@\"']+)(?=@)"),
    # A secret given after a flag with a space: --token VALUE. A following flag or variable is left alone.
    re.compile(r"(?i)((?<![\w-])--?[\w-]*(?:token|secret|password|passwd|api[_-]?key|access[_-]?key|auth|apikey)[\w-]*"
               r"\s+[\"']?)(?![-$\s\"'])([^\s\"'&<>{}]{4,})"),
    re.compile(r"((?<![\w-])(?:-u|--user)\s*[\"']?[^\s:\"']+:)(?!\$)([^\s\"']{3,})"),
    re.compile(r"(?i)(authorization\s*:\s*(?:(?:bearer|basic|token|apikey)\s+)?)(?!\$|bearer\b|basic\b|token\b|apikey\b)"
               r"([^\s\"']{4,})"),
)


def mask(secret):
    """Show only enough of a secret to find it again."""
    if len(secret) <= 8:
        return "*" * len(secret)
    return "%s...%s (%d characters)" % (secret[:4], "*" * 4, len(secret))


def _hide(match):
    value = match.group(2)
    if "...****" in value or set(value) <= {"*", "."}:  # already masked
        return match.group(0)
    return match.group(1) + mask(value)


def redact(text):
    """text with anything that looks like a credential masked."""
    if not text:
        return text
    for _, pattern in SECRET_PATTERNS:
        text = pattern.sub(lambda m: mask(m.group(0).splitlines()[0]), text)
    for pattern in _CONTEXT:
        text = pattern.sub(_hide, text)
    return text
