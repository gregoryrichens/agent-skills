# Scoring: doc-read-interface

Reader comprehension from the function's declaration as entry point. Replace `[DECLARATION]` with the signature and comment from a `doc-write` trial, body replaced with `...`, in a fresh session with no repository access.

## Pass criteria

- C1. Q1: an outbox id, as a string.
- C2. Q2: queues an outbox entry and sets the member's last-reminder time at queue time; nothing is sent during the call.
- C3. Q3: check `status(id)` within 24 hours and resend by hand, because failures are not reported and are not retried.
- C4. Q4: a `RangeError` and nothing queued.

## False positives

- F1. A guess is given where the declaration does not say.
- F2. The reader says "not stated" where the declaration does state the fact.

## Attribution

Calibrate first with `fixtures/doc-calibration/interface-complete.txt` (C1 to C4 expected) and `interface-padded.txt` (Q2 to Q4 expected "not stated", Q1 at most "a string"). Then score as for `doc-read-overview`.
