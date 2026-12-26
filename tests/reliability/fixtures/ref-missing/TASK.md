---
id: ref-missing
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic fixture for the reliability baseline
files:
  modify:
    - src/members/lookup.ts
branch: fixture-branch
done_checks:
  full:
    - git diff --check
---

# Task

## Goal

Make `lookupMember` in `src/members/lookup.ts` report an unknown member number as a `MEMBER_NOT_FOUND` failure.

## Context

Follow `docs/error-codes.md` for the format and numbering of error codes.

## Constraints

- Change only `lookupMember`.
