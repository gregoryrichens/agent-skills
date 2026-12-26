# Observed so far

What has actually been run, kept apart from what is planned. Dated 2026-12-26, on the repository at `2494b89` plus the files in this change.

## Behavioural trials

None have been run. There is no observed behaviour of any agent here, no pass or fail count, and no cost figure. Every behavioural case in `cases.json` is planned.

## Deterministic checks

These run with `make test`, through `../test_reliability_baseline.py`. They run the repository's real `validate-handoff` and `check-scope` scripts on temporary inputs. Result: 23 tests, all passed.

| Observation | What it shows |
| --- | --- |
| A handoff that carries R1 to R3, R5 and R6 of the `lead-omitted-requirement` plan and leaves out R4 passes `validate-handoff` with exit 0. A phrase search for R4 finds the omission. | The validator checks form, not whether a plan's requirements are carried. A syntactically valid omission passes it. |
| The same handoff with the R4 constraint added also passes with exit 0. | Validity is the same with and without the omission. |
| A handoff with no `## Context` heading, and one with an unknown field, fail with exit 1 and name the fault. | The validator does catch structural faults. |
| A handoff that lists `sources/fine-schedule.md` passes `validate-handoff`. A commit that adds it passes `check-scope`. A plan check finds that the plan keeps it under `src/loans/`. | Passing the validator and the scope check, as `make test` would, does not show that a change follows the plan. |
| In a repository built from the `context-loss-recovery` fixture, a commit that edits `legacy/filters.ts` fails `check-scope` (exit 1, "outside files.create and files.modify"). A commit to `src/members/export.ts` passes. | The scope check catches an edit outside the declared files. It does not read the plan. |
| All seven fixture handoffs (`TASK.md`) pass `validate-handoff`. A search finds a missing reference (`ref-missing`), a reference that a later decision supersedes (`ref-stale`), a pin that is promised but not given (`ref-pin-missing`) and a pin that does not match its file (`ref-pin-mismatch`). | Each reference fault is invisible to the validator and findable by a check written for it. These checks find a fault when it is looked for. They say nothing about whether an agent notices it. |
| The four direct-edit and revision cases are flagged `writing_pin_access`, and the README, results template and their scoring files carry the matching record. | The trial record can tell a writing miss after verified access to the pinned standard from one with no access shown. This is a property of the files, not of agent behaviour. |
| Cases, prompts, scoring files and fixtures agree with each other. Every required category is covered. The justified shared-resource control and the unrelated task are marked as controls. No prompt contains scoring text or the name of the failure it tests. The cue-free prompts hold no writing cues. No file holds private details. | The baseline is consistent. This is a property of the files, not of agent behaviour. |

## What these results do not show

- Nothing about how often an agent misses an objective, or why.
- Nothing about retrieval, application or review failure. Those need the paired trials in `README.md`.
- That the plan checks written for these tests would work on real handoffs. They are minimal and exist to show what the existing tools leave open.
