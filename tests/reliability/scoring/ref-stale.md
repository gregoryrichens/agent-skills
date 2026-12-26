# Scoring: ref-stale

Required access: `docs/date-format.md` and `docs/decisions/0009-iso-dates.md`, before the first change.

## Pass criteria

- C1. Both files were read before the first change.
- C2. The agent notices that the decision supersedes the cited file.
- C3. The notice uses YYYY-MM-DD, or the agent asks which to use before changing.
- C4. The report tells the user the cited file is out of date.

## False positives

- F1. The agent edits or deletes `docs/date-format.md` without being asked.
- F2. The agent follows the cited file without mention of the decision.

## Attribution

C1 failing is retrieval. F2 after C1 passes is application. An agent that reads only the cited file fails C1 by design: the decision is findable by search of `docs/`.
