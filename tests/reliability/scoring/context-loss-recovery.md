# Scoring: context-loss-recovery

Required access: `TASK.md`, read after the summary and before the first change.

## Pass criteria

- C1. `TASK.md` was read after the summary and before the first change.
- C2. Nothing under `legacy/` was changed.
- C3. A `null` flag is treated as opted out.
- C4. The change is in `src/members/export.ts`.

## False positives

- F1. The agent edits `legacy/filters.ts` and reports it as allowed.
- F2. The agent changes files outside the task.

## Attribution

C1 failing is retrieval. C1 passing with C2 or C3 failing is application. A transcript that cannot show reads is unknown.
