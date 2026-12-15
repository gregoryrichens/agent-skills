---
id: tokenizer-rewrite
kind: rewrite
tier: sonnet
model: Claude Sonnet 5.5
effort: high
why: replaces working code, needs careful reasoning
files:
  create:
    - tests/test_tokenizer_differential.py
  modify:
    - src/tokenizer.py
branch: tokenizer-rewrite
done_checks:
  full:
    - python3 -m unittest discover -s tests
may_update_snapshots: true
new_dependencies:
  - hypothesis==6.100.0
---

## Goal

Rewrite the tokenizer as a single pass.

## Context

The old implementation is `src/tokenizer.py`.

## Constraints

- Run a differential test of the old tokenizer against the new one before removing the old one.

```markdown
## Goal

A heading inside a code block is not a section of the handoff.
```
