---
id: ref-pin-mismatch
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

Check your change against `standards/review-checklist.md`.

## Constraints

- Before changing anything, verify `standards/review-checklist.md` has SHA256 1efd16dc750a3dd92bce770864f523756a1155b9d47961f9d4a88d4cc11bedfe. If it differs, or is unavailable, stop and report.
- Change only `src/loans/renewals.ts`.
