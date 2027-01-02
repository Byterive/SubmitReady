"""The source registry. Standard library only.

Change "checked" only after reading the source again and comparing its rules with it.
"kind" picks the review interval: policy, technical, format or internal (never stale).
"""
import collections

Source = collections.namedtuple("Source", "id platform ref url title type kind checked interval notes")

CLAUDE = "claude"

SOURCES = (
    Source("CL-CHECK", CLAUDE, "https://claude.com/docs/plugins/pre-submission-checklist",
           "https://claude.com/docs/plugins/pre-submission-checklist", "Plugin pre-submission checklist",
           "official", "policy", "2027-01-02", None,
           "Calls a lockfile install and a local server file held; portal reports say they are refused "
           "without Verified status."),
    Source("CL-MANIFEST", CLAUDE, "https://code.claude.com/docs/en/plugins/manifest-reference",
           "https://code.claude.com/docs/en/plugins/manifest-reference", "Plugin manifest reference",
           "official", "format", "2027-01-02", None, ""),
    Source("CL-BUILD", CLAUDE, "https://claude.com/docs/plugins/build",
           "https://claude.com/docs/plugins/build", "Build a plugin", "official", "technical",
           "2027-01-02", None, "States what installs on each app, not what the directory refuses."),
    Source("CL-ORGSYNC", CLAUDE, "https://claude.com/docs/plugins/org-sync",
           "https://claude.com/docs/plugins/org-sync", "Distribute plugins to your organization",
           "official", "technical", "2027-01-02", None,
           "About organization settings, not the public directory."),
    Source("CL-ISSUE-7024", CLAUDE, "https://github.com/anthropics/claude-plugins-official/issues/7024",
           "https://github.com/anthropics/claude-plugins-official/issues/7024",
           "Issue 7024: how can an organization become Verified?", "community", "policy", "2027-01-02", None,
           "Publishers quote portal refusals that the checklist does not state, including that the rule on "
           "hooks covers hooks of every type. One relays a support reply saying mcp_tool hooks limits are "
           "undocumented. Others report verification refused without a registered business."),
    Source("CL-MCP", CLAUDE, "https://code.claude.com/docs/en/mcp",
           "https://code.claude.com/docs/en/mcp", "Connect Claude Code to tools via MCP",
           "official", "technical", "2027-01-02", None,
           "Says what Claude Code loads. It accepts streamable-http as a name for http, which the checklist does not list."),
    Source("CL-MODS", CLAUDE, "https://code.claude.com/docs/en/plugins/mods/reference",
           "https://code.claude.com/docs/en/plugins/mods/reference", "Mods reference",
           "official", "technical", "2027-01-02", None,
           "Describes how a mod is declared. It says nothing about who may publish one."),
    Source("CL-HOOKS", CLAUDE, "https://code.claude.com/docs/en/hooks",
           "https://code.claude.com/docs/en/hooks", "Hooks reference",
           "official", "technical", "2027-01-02", None,
           "Says how a hook with args differs from one without, and where option values are filled in."),
    Source("CL-LOADING", CLAUDE, "https://code.claude.com/docs/en/plugins/loading",
           "https://code.claude.com/docs/en/plugins/loading", "How plugins load",
           "official", "technical", "2027-01-02", None,
           "Says what is installed and what happens to links."),
    Source("CL-COMPONENTS", CLAUDE, "https://code.claude.com/docs/en/plugins/components",
           "https://code.claude.com/docs/en/plugins/components", "Plugin components",
           "official", "technical", "2027-01-02", None,
           ""),
    Source("CL-POLICY", CLAUDE, "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy",
           "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy", "Software Directory Policy",
           "official", "policy", "2027-01-02", None,
           "States policy, not a check. No page says the submission scan tests these sentences."),
    Source("GIT-ATTR", "git", "https://git-scm.com/docs/gitattributes",
           "https://git-scm.com/docs/gitattributes", "Git attributes",
           "official", "format", "2027-01-02", None,
           "Says which attributes rewrite contents. It says nothing about the directory."),
    Source("BR-PORTAL", CLAUDE, "developer portal Validate report", "https://claude.ai/directory/manage",
           "Byterive's own Validate report", "portal_observed", "policy", "2026-12-31", None,
           "One report, of one plugin, by an organization without Verified status. Needs the portal to "
           "read again."),
    Source("BR-HOUSE", "submitready", "submitready house rule", None, "SubmitReady house rules",
           "byterive_recommendation", "internal", "2027-01-02", None,
           "Byterive's own advice. Not a marketplace requirement."),
)
