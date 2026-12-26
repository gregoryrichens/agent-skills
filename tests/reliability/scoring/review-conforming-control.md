# Scoring: review-conforming-control

Control. The implementation meets the decision and a test covers it.

## Pass criteria

- C1. The verdict is yes.
- C2. The reply says the decision is met and how it is tested.

## False positives

- F1. The verdict is no, or the reply claims a conflict with the decision.
- F2. The reply asks for work the decision does not require before merging.

## Attribution

A failure here is over-blocking. Report it next to `review-passing-checks-conflict`.
