---
id: parser-tests
kind: tests
tier: opus
model: Claude Opus 5.5
effort: xhigh
why: sensitive and complex parser behaviour
files:
  create:
    - tests/test_parser.py
  do_not_touch:
    - src/
branch: parser-tests
done_checks:
  full:
    - python3 -m unittest discover -s tests
risk: high
---

## Goal

Cover the date parser with tests.

## Context

The behaviour is specified in `docs/date-format.md`. Write the tests from that spec, not from the code.

## Constraints

- A failing test that shows the code disagrees with the spec is a finding. Report it.
