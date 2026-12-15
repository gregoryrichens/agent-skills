---
id: logger-codemod
kind: codemod
tier: sonnet
model: Claude Sonnet 5.5
effort: high
why: codemod with tests, needs careful reasoning
files:
  create:
    - codemods/print-to-logger/rule.yml
    - codemods/print-to-logger/rule-test.yml
branch: logger-codemod
done_checks:
  full:
    - ast-grep test -c codemods/sgconfig.yml
---

## Goal

Add an ast-grep rule that rewrites `print(x)` to `logger.info(x)`, with a test for the rule.

## Context

`logger` is already imported in every file the rule targets.

## Constraints

- Add the rule only. Don't apply it.
