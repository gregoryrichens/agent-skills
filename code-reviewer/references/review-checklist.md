# Review Checklist

## Scope

- [ ] Does the change meet the requirements, rather than only claim to?
- [ ] Is it the simplest change that does? Flag extra files, abstractions, prose and tests.

## Correctness

- [ ] Does the change do what it claims to?
- [ ] Edge cases handled: empty, null, very large, concurrent?
- [ ] Error paths handled, not swallowed?

## Security

- [ ] Input validated and escaped?
- [ ] No secrets, tokens or credentials committed?
- [ ] Auth and permission checks in place?

## Readability

- [ ] No dead code?
- [ ] Does the change invent new terms that are nonsensical or not explained?
- [ ] Could a human understandably follow all edited files?
- [ ] Could an agent?
- [ ] Comments explain *why*, not *what*?

## Tests

- [ ] New behaviour covered?
- [ ] Tests would fail if the change were reverted?

## Operations

- [ ] Logging and metrics where useful?
- [ ] Migrations or config changes documented?
