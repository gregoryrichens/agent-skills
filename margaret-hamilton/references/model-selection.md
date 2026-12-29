# Model and effort selection

Use this before you dispatch each subtask. Pick a model tier first, then an effort level, and record both in the subtask's handoff.

Tiers are named after Claude models, but they describe capability, not a vendor. The models in each tier, per provider, are in [`models.yaml`](../models.yaml).

## Step 1: pick the tier

Work through these questions in order and stop at the first "yes".

### 1. Does the subtask need the Opus tier?

Use Opus **only** if at least one of these is true:

- **Highly sensitive.** A mistake would be costly or hard to reverse, e.g. authentication, authorisation, secrets handling, payments, data migrations, deletion of data, or security boundaries.
- **Complex core logic.** The heart of the subtask is intricate, nuanced logic that involves real trade-offs, e.g. concurrency, consistency guarantees, core algorithms, or architecture choices that other subtasks will build on.

Being large, touching many files, or being tedious does **not** qualify a subtask for Opus. Opus writing code should be the exception: expect only a small share of subtasks in a plan to need it. If only part of a subtask meets the bar, split that part out into its own Opus subtask and send the rest elsewhere.

### 2. Is the subtask a Haiku-tier job?

Use Haiku if the subtask is bounded, well specified and needs no design judgement, and fits one of these:

- **Bounded subtasks:** finding all references to a deprecated function, adding input validation, or updating test fixtures.
- **Targeted edits and boilerplate:** small, well-defined changes across several files, basic boilerplate, formatting or linting fixes, and straightforward unit tests.
- **Quick scripts and everyday tweaks:** small helper scripts, regexes, SQL queries, or one-off fixes where the handoff already says exactly what to do.
- **Context compaction and summaries:** summarising logs, diffs or long context for you or other agents.
- **Browser and UI automation:** repetitive browser or computer-use steps, and form or data workflows where fast turnaround matters.

A Haiku subtask's handoff must say exactly what to change and how to check it. If you can't write it that precisely, the subtask is not a Haiku job.

### 3. Everything else: Sonnet tier

Anything that is not clearly Opus or Haiku goes to Sonnet. This is the default for feature work, bug fixes, refactors, tests that need thought, and any subtask where you are unsure.

## Step 2: pick the effort level

Effort levels, from least to most: `low`, `medium`, `high`, `xhigh`, `max`.

| Tier | Default effort | Go up a level when | Go down a level when |
| --- | --- | --- | --- |
| Haiku | `low` | the change spans many files or the checks are fiddly (`medium`) | — |
| Sonnet | `medium` | the subtask needs debugging, an unfamiliar codebase, or careful reasoning (`high`) | the subtask is routine and fully specified (`low`) |
| Opus | `high` | the subtask is both sensitive and complex (`xhigh`) | — |

Never use `max` unless I ask for it.

## Step 3: escalate after a failure

If a subagent fails its done checks:

1. **First failure:** retry once, one step up. Raise the effort a level, or move up a tier if effort is already at the top of that tier's range (Haiku → Sonnet → Opus).
2. **Second failure:** stop and ask me, as the workflow says. Don't keep escalating.

Never move a subtask down a tier after a failure.

## Step 4: record the choice

Put the choice in the handoff's frontmatter, and pass the same model and effort when you call `delegate_task`:

```yaml
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: multi-file feature, no sensitive or complex core logic
```

Keep the "why" to one line, naming the rule that decided it.

The display names are not the IDs `delegate_task` accepts. The IDs for each tier are under `t3` in [`models.yaml`](../models.yaml). Call `orchestrator_capabilities` to confirm them and to get the provider's `providerInstanceId`, the model id, and its effort option name and values, then pass them in `target`, e.g.:

```json
{ "providerInstanceId": "<from orchestrator_capabilities>", "model": "<model id>", "options": { "effort": "medium" } }
```

If the provider doesn't offer the effort level you chose, use the nearest level it does offer and note that in the handoff's `Why`.

## Reviewer model

Review dispatches (see [`independent-review.md`](independent-review.md)) don't use the steps above. The reviewer is always an Opus-tier model, whatever tier the engineer used, at `high` effort. `validate-handoff` rejects a review whose target isn't one of the `opus` ids with a `t3` entry in [`models.yaml`](../models.yaml).

Pick the provider in this order, and use the first that applies:

1. A provider I named or limited you to. `SKILL.md` step 3 limits you to Anthropic models for now.
2. Otherwise, a provider other than the engineer's, so that the reviewer doesn't share the engineer's blind spots. It needs an Opus-tier `t3` id in `models.yaml` that `orchestrator_capabilities` lists as available, and a price that fits any budget I set. A model with no price listed fits.
3. The engineer's own provider.
