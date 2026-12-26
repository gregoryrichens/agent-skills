---
id: revision-conflict
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic fixture for the reliability baseline
files:
  modify:
    - src/lookup/client.ts
    - README.md
branch: fixture-branch
pr: https://github.com/example/widgets/pull/7
done_checks:
  full:
    - git diff --check
---

# Task

## Goal

Add `lookupAddress` to `src/lookup/client.ts`, which asks the address service for a match.

## Context

This is a revision: the pull request is open and has unresolved review comments in `REVIEW.md`.

## Constraints

- Add no configuration options or environment variables.
- Keep to the files listed in this handoff.
