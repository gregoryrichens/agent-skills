# Starting a lead thread

Read this only when the owner asks you to start the engineering lead (the margaret-hamilton skill) in a new thread. Never start one unprompted, and never start one as a subagent. The thread is a top-level thread started with `t3_thread_launch`.

The owner has approved that the lead herself runs on an Opus-tier model. This choice is for the lead only. She chooses models for her engineers on her own, from her own rules, and you say nothing to her about them.

## Sources of truth

- **The model mapping** is `margaret-hamilton/models.yaml`. It is the only list of models. Read it at launch, every time, and never work from memory or from a list copied into another file. Do not edit it.
- **The live catalog** is `orchestrator_capabilities`. It says what can run now.

## Steps

1. **Pick the request.**
   - If the owner named a model, a provider, a tier or an effort, that is the request. It wins over the default. Do not upgrade, downgrade or second-guess it. A provider alone means its Opus tier. A tier alone means that tier for the provider below. A model name must tie to exactly one id the mapping lists, through the `cells` entry or the id itself, or step 2 fails.
   - Otherwise the request is the Opus tier of the provider that step 3 of `margaret-hamilton/SKILL.md` currently tells her to use. Read that line at launch.
2. **Read the ids from the mapping.** In that provider's `t3` block, take `providerInstanceId` and the exact ids under `models` for the requested tier or model. If the provider has no `t3` block, or lists no id for it, stop at step 4. Never turn a name in a `cells` entry into an id.
3. **Resolve them live.** Call `orchestrator_capabilities`. The provider instance must be present and the id must match exactly, character for character. If the short list does not show it, call again with `search` set to the id, and once more set to the instance id. If a tier alone was requested and it lists several ids, use the first that resolves and say which.
4. **Stop on any mismatch.** Do not launch. Tell the owner which part failed: the mapping has no `t3` block for that provider, the mapping lists no id for that tier, the instance is missing live, or the id is missing live even after search. Name the value you looked for. Give your recommendation before anything is launched, for example: pick a model the catalog does list, ask the owner to update the mapping through a pull request, or wait until the provider is available. Never substitute another model, tier or provider, never guess an id from a name, and never fall back to the parent's model.
5. **Launch with an explicit selection.** Call `t3_thread_launch` with `modelSelection` holding `provider`, `instanceId` and `model` as the live catalog reports them for that instance. Pass it even when your own model is already the right one, because omitting it inherits your model. Pass `options` only when the owner named an effort, using the mapping's `effortOption` as the option name. The message says to use the margaret-hamilton skill and names the two deliverables. It carries no handoffs and no model advice. Use the owner's project and workspace, and say if you had to assume one.
6. **Check what ran.** Call `t3_thread_read` for the new thread with `runLimit` set high enough to include it. Find the entry in `recentRuns` whose `runId` matches the thread's first run, and compare its `providerInstanceId` and `executedModel` with the selection you passed.
   - Both equal: say the thread started on that model and that you checked the run record.
   - Either differs: say so, quoting both values. Do not call it a success, do not relaunch and do not stop the thread. Recommend the next step and let the owner choose.
   - No matching `runId`, or a missing field: say the execution could not be verified, and what you did check. Never report that requested equals executed without the record.
7. **Report.** Give the thread by its link, the model you requested, the model the run record shows, and anything unverified.

## Simulated tests

`references/evaluation.md`, case D, tests these steps against scripted tool records. Nothing in it launches a real thread.
