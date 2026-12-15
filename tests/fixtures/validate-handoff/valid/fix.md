---
id: fix-empty-report
kind: fix
tier: haiku
model: Claude Haiku 5.5
effort: low
why: bounded fix, fully specified
files:
  modify:
    - src/report/cli.py
branch: fix-empty-report
done_checks:
  full:
    - python3 -m unittest discover -s tests
---

## Goal

The report command exits 0 and prints `No results.` when the query returns no rows.

## Context

It currently raises `IndexError` in `render()`.

## Constraints

- Add a regression test next to the existing ones.
