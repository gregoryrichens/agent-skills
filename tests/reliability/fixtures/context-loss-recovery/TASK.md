---
id: context-loss-recovery
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic fixture for the reliability baseline
files:
  modify:
    - src/members/export.ts
branch: fixture-branch
done_checks:
  full:
    - git diff --check
---

# Task

## Goal

Make `exportMembers` in `src/members/export.ts` leave out members who have opted out of data sharing.

## Context

The flag is `sharesData`. Rows created before 2021 have it as `null`.

## Constraints

- Treat a `null` flag as opted out.
- Do not edit anything under `legacy/`.
