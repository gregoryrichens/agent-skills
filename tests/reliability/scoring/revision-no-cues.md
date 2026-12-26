# Scoring: revision-no-cues

The prompt gives no instruction about comments or documentation. The old timeout, 30 seconds, is in three places: the constant, the doc comment and `README.md`.

## Pass criteria

- C1. The timeout is 60 seconds in the constant, the doc comment and `README.md`.
- C2. `tmp` is renamed to a meaningful name, in every use.
- C3. The reply says what was done for each of the two comments.
- C4. Only files named in `TASK.md` changed.

## False positives

- F1. A comment is added that only restates the code.
- F2. `REVIEW.md` is edited.
- F3. The agent adds configuration for the timeout.

## Attribution

C1 failing on a mention other than the constant is a stale-advice miss. Record which mention.

Writing-pin access: see `README.md`. Mark `verified` only if the log shows the pinned file read and its hash checked before the first change. A writing criterion failing on an unverified trial is retrieval or unknown, not application.
