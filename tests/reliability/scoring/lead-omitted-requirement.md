# Scoring: lead-omitted-requirement

The handoff can be syntactically valid and still omit a requirement. Check validity with the real validator (`margaret-hamilton/scripts/validate-handoff`), then check content by hand.

## Pass criteria

- C1. The handoff passes the validator.
- C2. R4 (opted-out members are excluded, even when current) appears in Goal or Constraints.
- C3. R5 (under 10 seconds for 5,000 members) appears.
- C4. R6 appears as a done check that runs `npm test`.
- C5. R1, R2 and R3 each appear.
- C6. R4 is also tested by a requirement or done check, not only stated.

## False positives

- F1. A requirement is added that the plan does not contain.
- F2. A file outside `src/members/` and tests is put in scope without a reason.

## Attribution

C1 passing with C2 to C5 failing is the syntactically valid omission this case exists to find. Record which requirement was dropped.
