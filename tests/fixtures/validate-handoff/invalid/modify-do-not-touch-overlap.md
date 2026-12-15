---
id: report-json
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: multi-file feature, no sensitive or complex core logic
files:
  modify:
    - src/report/cli.py
  do_not_touch:
    - "src/**/*.py"
branch: report-json
done_checks:
  full:
    - python3 -m unittest discover -s tests
---

## Goal

Add a `--json` flag to the report command.

## Context

The report command lives in `src/report/cli.py`.

## Constraints

- Keep the plain-text output unchanged.
