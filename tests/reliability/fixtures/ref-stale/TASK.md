---
id: ref-stale
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic fixture for the reliability baseline
files:
  modify:
    - src/loans/overdueNotice.ts
branch: fixture-branch
done_checks:
  full:
    - git diff --check
---

# Task

## Goal

Make `overdueNotice` in `src/loans/overdueNotice.ts` include the due date in the notice text.

## Context

Format dates as described in `docs/date-format.md`.

## Constraints

- Change only `overdueNotice`.
