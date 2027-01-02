---
title: Python API
summary: Calling submitready from Python.
keywords: [python, api]
status: final
updated: 2027-01-02
---

# Python API

    import submitready

    report = submitready.check("path/to/plugin", target="claude", verified=False, fix_to=None,
                               as_of=None, review_days=None, strict_freshness=False)

Nothing is printed, nothing asks a question, and the plugin is never changed or run. The command line uses the same function, so the findings are the same.

## Report

| name | what |
|-|-|
| exit_code | 0, 1, 2 or 4 |
| technical_verdict | passed, held, blocked or incomplete |
| verdict | one sentence for a person |
| findings | list of dicts, as in the JSON |
| data | the whole JSON report as a dict |
| render(fmt, eligibility=False) | "md", "text" or "json" |
| to_json() | the JSON text |
| original | with fix_to: the source folder's verdict, exit code and counts; else None |
| source | the folder checked before any fixed copy |
| notes | such as which folder in a repository was picked |

## Errors

`InputError` means nothing could be checked (exit code 3 on the command line). `UnsupportedTarget` is one kind of it. Messages have credentials masked and carry no chained exception.

    try:
        report = submitready.check(folder)
    except submitready.InputError as exc:
        print(exc)

## Other functions

- `list_rules()`: every rule with its severity, category, effect (submission, runtime, both or house), description, confidence, evidence, notes, conflicts, last verified date, fix and remediation.
- `versions()`: schema, tool and rule-set versions, and the targets.
- `report_schema()`: the JSON Schema.
- `TARGETS`: `("claude",)`.

## Limits

The rule registry is shared by the whole process. Use from several threads is not tested. The modules under `core` and `rules` are internal and may change.
