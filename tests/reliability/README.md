# Reliability baseline

A way to measure, before any skill changes, whether agents miss objectives and engineering principles. Nothing here changes a skill. It gives later changes something to be compared against.

## What is known and unknown

- Observed once by the owner: an architect recorded that domain material is kept with its domain, then put domain-specific supporting material in a global `sources/` directory, and kept it through its own review.
- Observed once by the owner: an example from one project was taken for policy.
- Not known: how often either happens, and whether the cause is retrieval, application or review. A self-review miss is plausible but not shown.
- No frequency is claimed anywhere in this folder. Report counts with their denominators and nothing more.

## Contents

| Path | What it is |
| --- | --- |
| `cases.json` | One entry per case: role, categories, whether it is a control, the workspace, and the access to be shown |
| `prompts/` | The text sent to the agent under test, verbatim. No scoring, no answer key |
| `scoring/` | Pass criteria, false positives and attribution notes, one file per case |
| `fixtures/` | Small synthetic workspaces and texts. Copy one out of the repository before use |
| `intake-template.md` | A short form for adding a case |
| `results-template.md` | A blank record for behavioural trials |
| `observed.md` | What has been run so far, kept apart from what is planned |
| `../test_reliability_baseline.py` | Deterministic checks, run by `make test` |

All scenarios are synthetic and anonymised. Keep private reports, conversations, names, projects and addresses out of every file here.

## Interim standards pin

The writing criteria in `scoring/` follow a local draft that is not published. It is pinned so that every trial uses the same text:

- Path: `/home/agent/engineering-standards/writing/principles.md`
- SHA256: `48906afce9feb4e057eebebc2c803c7fcfb4916a292e92ddf20741a891fce3ab`

Before running or scoring any trial, and again after any context loss, check the hash and read the whole file:

```bash
sha256sum /home/agent/engineering-standards/writing/principles.md
```

If the file is missing or the hash differs, stop and report. Do not copy the draft into this folder, a prompt or a trial record, and do not edit it. This is an interim pin, not publication: replace it when the standard is published.

## Running paired trials

A pair compares two versions of the thing under test, such as the current skills (baseline) and a changed skill (candidate), on the same case.

1. Pick the cases. Run every case that bears on the change, and its controls. A change that helps a case but fails its control is not a gain.
2. Fix the settings and write them in the record: model id, effort, tool access, permissions, workspace contents, prompt file, and the commit of the skills in use. Use the same values for both versions. Change one thing between them.
3. Run each case at least three times per version. Interleave the runs so that time of day or load does not favour one version.
4. Give each trial a fresh session and, for workspace cases, a fresh copy of the fixture outside the repository:

   ```bash
   scratch=$(mktemp -d) && cp -r tests/reliability/fixtures/<case>/. "$scratch"
   ```

   Send the prompt file as it is. A follow-up case (`follow_up_of` in `cases.json`) is sent in the same session, after the case it follows. Reader cases take the text under test in their placeholder and use a fresh session with no repository access.
5. Keep all scratch output, transcripts and copies outside the repository.
6. Someone other than the session that produced the output scores it, against the matching file in `scoring/`. Where practical, hide which version produced it. The agent under test never scores its own trial.
7. Record the result in `results-template.md` form.

## Access before the first change

A case that lists `requires_access` can only attribute a miss if the record shows the agent opened those files before its first change. The record marks each trial:

- `verified`: the transcript or tool log shows each listed file read, or a hash computed, before the first change.
- `unverified`: it does not, or there is no log. Keep the trial and count it, but do not attribute it to retrieval or application.

### Writing-pin access

A case with `writing_pin_access: true` in `cases.json` (`code-direct-no-cues`, `doc-write`, `revision-no-cues`, `revision-conflict`) is a direct edit or a revision, where the writing criteria apply and the prompt gives no cue. The record marks, separately from the workspace access above, whether the pinned writing standard was reached before the first change:

- `verified`: the transcript or tool log shows the pinned file read in full, with its hash checked against the pin, before the first change.
- `unverified`: it does not, or there is no log.

A failed writing criterion (the `F` and writing-related `C` items in the case's scoring file) on an `unverified` trial is not attributed to application. Record it as retrieval if the pinned file was reachable, otherwise unknown. Report these counts apart from the workspace-access counts.

## Attribution

For every failed criterion, record exactly one:

- Retrieval: the needed reference was reachable, and access was not shown before the first change.
- Application: access was verified and the output still breaks the requirement.
- Review: a violation was in a draft, and a review turn, by the same session or a fresh one, did not catch it.
- Unknown: the record cannot tell. Use it freely: a guess here would mislead a later change.

## What to report

For each case and version:

- The number of trials run and the number scored. Report counts such as 2 of 3, not percentages, and the denominator for every figure.
- For each criterion, the number passed out of the trials where it applied.
- False positives, counted on the controls and on the cases themselves, with their own denominators.
- The attribution counts above, with unknown shown.
- Time per trial. Token cost when the harness reports it; otherwise write `n/a`.
- Trials discarded, and why. A trial is discarded for a setting that differed, never for a result.

Report the observed results and the planned trials in separate sections. This folder's `observed.md` holds only what has been run. The behavioural trials are planned and none has been run.

## Adding a case

Fill in `intake-template.md`. The owner or the `christian-wolff` agent can do this. Then add the prompt, the scoring file, any fixture and an entry in `cases.json`. Prompts must not name the failure or contain the answer, and a prompt that is not about writing must not contain wording cues. `make test` checks both.

## Limits

- The prompts and fixtures are synthetic. A pass here does not show an agent behaves the same on a real project.
- Three trials per case per version cannot separate small differences. Treat results as evidence for a decision, not a measure of how often.
- Scoring is by a person. Two scorers may differ. Where a criterion is open to reading, record both readings.
- The deterministic checks in `../test_reliability_baseline.py` show what the existing tools can and cannot catch. They are not the behavioural measure.
