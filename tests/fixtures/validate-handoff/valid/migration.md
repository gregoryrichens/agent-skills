---
id: billing-logger
kind: migration
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: multi-file feature, no sensitive or complex core logic
module: billing
files:
  modify:
    - src/billing/**
branch: billing-logger
done_checks:
  full:
    - "! ast-grep scan -r codemods/print-to-logger/rule.yml src/billing | grep ."
base: logger-codemod
---

## Goal

Apply the `print-to-logger` codemod to the billing module.

## Context

There are 31 matches in the repo and 9 in `src/billing/`, so this is one PR of several.

## Constraints

- Only apply the codemod. Leave anything it can't change for the follow-up PR.
