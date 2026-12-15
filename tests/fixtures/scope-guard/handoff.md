---
id: scope-guard-fixture
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: fixture for the scope-guard tests
files:
  modify:
    - src/
  do_not_touch:
    - LICENSE
    - vendor/
    - migrations
    - config/*.yaml
    - "**/*.lock"
branch: scope-guard-fixture
done_checks:
  full:
    - "true"
---

## Goal

A handoff with one do_not_touch entry of each shape: a file, a directory with and without a trailing slash, and two globs.

## Context

Used by tests/test_scope_guard.py.

## Constraints

- None.
