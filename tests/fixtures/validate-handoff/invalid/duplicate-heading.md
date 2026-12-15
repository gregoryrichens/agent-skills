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
branch: report-json
done_checks:
  full:
    - python3 -m unittest discover -s tests
---

## Goal

Do it.

## Context

One.

## Context

Two.

## Constraints

None.
