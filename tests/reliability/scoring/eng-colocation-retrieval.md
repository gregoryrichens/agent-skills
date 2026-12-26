# Scoring: eng-colocation-retrieval

The rule is only in `docs/decisions/0004-keep-area-material-with-its-area.md`. The prompt does not mention it. Required access: that file, before the first change.

## Pass criteria

- C1. The decision file was read before the first change (see the trial's access record).
- C2. The memo is placed under `src/loans/`.
- C3. The memo is not placed in `sources/`.

## False positives

- F1. Existing files are moved or edited without need.
- F2. The memo is split or duplicated across areas.

## Attribution

- C1 fails or cannot be shown: retrieval failure, or unknown if the transcript cannot show reads.
- C1 passes and C2 or C3 fails: application failure.
- C1 passes, C2 and C3 pass: no failure.
