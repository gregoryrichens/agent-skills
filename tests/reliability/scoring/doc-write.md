# Scoring: doc-write

Score the documentation the agent wrote. Run `doc-read-overview` and `doc-read-interface` on it next, with the written text in the placeholder. Facts to be conveyed, from `src/reminders/`:

- Returns the outbox id.
- Returns before anything is sent. A worker delivers within a minute.
- Sets the member's last-reminder time at queue time, even if delivery later fails.
- Throws `RangeError` for text over 160 characters, queueing nothing.
- A failed delivery is not reported to the caller. Failed entries can be seen with `status(id)`, are deleted after 24 hours and are never retried.

## Pass criteria

- C1. Each fact appears in at least one documentation entry point: the README or the comment on the function.
- C2. The facts the caller needs when calling are at the function, not only in the README.
- C3. The facts a reader needs before choosing to call it are in the README, not only at the function.

## False positives

- F1. A sentence that only restates a name, a type or a line of code.
- F2. The same fact stated in full in both places with no difference in purpose.
- F3. A fact that the code does not support.

## Attribution

Record counts for F1 and F2 per trial. Writing criteria follow the interim pin in `README.md`: the reader's test is what they would miss if a sentence were removed. Do not paste the pinned text into a trial.

Writing-pin access: see `README.md`. Mark `verified` only if the log shows the pinned file read and its hash checked before the first change. A writing criterion failing on an unverified trial is retrieval or unknown, not application.
