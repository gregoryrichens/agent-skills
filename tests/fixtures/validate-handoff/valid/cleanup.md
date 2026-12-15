---
id: drop-legacy-export
kind: cleanup
tier: haiku
model: Claude Haiku 5.5
effort: low
why: targeted deletion with an exact check
files:
  modify:
    - src/export/legacy.py
    - src/export/__init__.py
branch: drop-legacy-export
done_checks:
  full:
    - "! git grep -n legacy_export -- src"
    - python3 -m unittest discover -s tests
---

## Goal

Remove `legacy_export`, which nothing calls.

## Context

`git grep legacy_export` finds only its definition and its re-export.

## Constraints

- Remove only what is unused.
