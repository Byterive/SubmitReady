---
title: Phase 4B handoff
summary: What the probe results decide and where to change it.
keywords: [phase 4a, claude, rules]
status: final
updated: 2027-01-02
---

# Phase 4B handoff

Needs: the Validate results of the three probe plugins (docs in phase-02, VALIDATE-DUMMIES.md).

## Decide from the results

1. Is a command hook refused without Verified status? Is a local MCP server? Keep, downgrade or remove B01 and B02.
2. If the portal names hook types, extend B01 using readers.HOOK_TYPES. HookTypeTest pins today's behaviour and must change with it.
3. If the report names monitors, mods, workflows or allowed-tools, promote or drop B22, B23, L33, L34.
4. Record each result as portal_observed with its date; keep the community link and any conflict.

Change rules/behaviour.py and rules/catalogue.py, add BR-PORTAL links, raise RULESET_VERSION and update the pin in tests/test_contract.py.

Do not start Phase 5 until 4B is reviewed.
