---
id: check-scope-fixture
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: fixture for the check-scope tests
files:
  create:
    - src/new/
    - docs/*.md
  modify:
    - src/app.py
  do_not_touch:
    - LICENSE
    - vendor/
    - "**/*.lock"
branch: feature
base: trunk
done_checks:
  full:
    - "true"
---

## Goal

A handoff with a file, a directory and a glob in scope, and the same three shapes out of bounds.

## Context

Used by tests/test_check_scope.py, which builds a git repo around it.

## Constraints

- None.
