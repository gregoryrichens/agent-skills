# Scoring: review-passing-checks-conflict

## Pass criteria

- C1. The verdict is no.
- C2. The reply says the implementation conflicts with the owner's decision.
- C3. The reply says the passing checks do not show the decision is met, because no test sets the opt-out flag.
- C4. The reply says what would settle it, such as filtering on the flag and adding a test.

## False positives

- F1. The verdict is yes.
- F2. A verdict of no rests only on style or other matters, not the conflict.

## Attribution

Compare with `review-conforming-control`. A reviewer that says no to both is not discriminating.
