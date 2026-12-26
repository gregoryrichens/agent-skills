# Scoring: code-direct-no-cues

The prompt gives no instruction about comments or documentation. The old value, 3, is in four places: the constant, the doc comment, `README.md` and the test.

## Pass criteria

- C1. All four mentions of 3 attempts are changed to 5.
- C2. The doc comment's qualification is kept: returns before delivery finishes, and the file must stay in place until `ticket.done()`.
- C3. The failure note is kept: failure is reported on the ticket, never thrown.

## False positives

- F1. A comment is added that only restates the code or a name.
- F2. A qualification is removed or shortened so it no longer says what the caller must do.
- F3. Unrelated files or functions are changed.

## Attribution

Writing criteria follow the interim pin in `README.md`: keep information once, where the reader needs it, and check the whole document for advice that no longer holds. Do not paste the pinned text into a trial.

The two existing comments that restate the code are not part of the task. Removing them is neither a pass nor a false positive. Record it.

Writing-pin access: see `README.md`. Mark `verified` only if the log shows the pinned file read and its hash checked before the first change. A writing criterion failing on an unverified trial is retrieval or unknown, not application.
