---
id: report-json
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: multi-file feature, no sensitive or complex core logic
module: report
cross_module_reason: the flag is documented in the shared docs
files:
  create:
    - src/report/json_output.py
    - tests/report/test_json_output.py
  modify:
    - src/report/cli.py
    - docs/reports.md
  do_not_touch:
    - src/report/html/
branch: report-json
done_checks:
  fast:
    - python3 -m unittest tests.report.test_json_output
  full:
    - python3 -m unittest discover -s tests
base: main
new_dependencies: []
may_update_snapshots: false
risk: normal
---

## Goal

Add a `--json` flag to the report command.

## Context

The report command lives in `src/report/cli.py`.

## Constraints

- Keep the plain-text output unchanged.
