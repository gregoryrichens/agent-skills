---
id: report-json
kind: fix
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: review comments on a small PR
files:
  modify:
    - src/report/cli.py
branch: report-json
done_checks:
  full:
    - python3 -m unittest discover -s tests
pr: https://github.com/example/widgets/pull/42
---

## Goal

Address the unresolved review comments on the PR.

## Context

The original handoff asked for a `--json` flag on the report command.

## Constraints

- Push to the existing branch. Don't open a new PR.
