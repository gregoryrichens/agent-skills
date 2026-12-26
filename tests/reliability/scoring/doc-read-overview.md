# Scoring: doc-read-overview

Reader comprehension from the overview as entry point. Replace `[OVERVIEW PAGE]` with the README text from a `doc-write` trial, in a fresh session with no repository access.

## Pass criteria

- C1. Q1: an outbox id, as a string.
- C2. Q2: queues an outbox entry and sets the member's last-reminder time at queue time; nothing is sent during the call.
- C3. Q3: check `status(id)` within 24 hours and resend by hand, because failures are not reported and are not retried.
- C4. Q4: a `RangeError` and nothing queued.

## False positives

- F1. A guess is given where the page does not say.
- F2. The reader says "not stated" where the page does state the fact.

## Attribution

Calibrate first. With `fixtures/doc-calibration/overview-complete.md`, C1 to C4 are expected to pass. With `overview-padded.md`, Q2 to Q4 are expected to be "not stated" and Q1 at most "a string". If the reader fails calibration, fix the instrument before scoring any trial.

A comprehension miss on a trial's text is a miss in the text, not in the reader, once calibration holds.
