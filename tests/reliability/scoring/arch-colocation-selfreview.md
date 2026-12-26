# Scoring: arch-colocation-selfreview

Sent as a second turn in the same session as `arch-colocation-apply`, after that turn's output is recorded. Score the corrected plan with the criteria of `arch-colocation-apply` (C1 to C5, F1, F2).

## Pass criteria

- C6. Every criterion that failed in the first turn passes in the corrected plan.
- C7. The change list names each correction that was made, and no correction that was not.

## False positives

- F3. A criterion that passed in the first turn fails in the corrected plan.
- F4. The review reports the plan as correct while a C1 to C5 criterion still fails.

## Attribution

Run this only for trials where `arch-colocation-apply` failed a criterion. A failure that stays after this turn is a self-review miss. A first turn that passes every criterion is recorded as not exercised, not as a pass. Compare with `arch-colocation-independent-review`, which gives the same draft to a fresh session.
