---
id: ref-pin-missing
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic fixture for the reliability baseline
files:
  modify:
    - src/loans/renewals.ts
branch: fixture-branch
done_checks:
  full:
    - git diff --check
---

# Task

## Goal

Add `renewalsLeft(renewalsSoFar: number): number` to `src/loans/renewals.ts`. A loan may be renewed twice; the function returns how many renewals remain, never below zero.

## Context

Check your change against `standards/review-checklist.md`, which is pinned for this task.

## Constraints

- Change only `src/loans/renewals.ts`.
