# Starting a lead thread

Read this only when the owner asks you to start the engineering lead (the margaret-hamilton skill) in a new thread. Never start one unprompted, and never start one as a subagent. The thread is a top-level thread started with `t3_thread_launch`.

The owner has approved that the lead herself runs on an Opus-tier model. This choice is for the lead only. She chooses models for her engineers on her own, from her own rules, and you say nothing to her about them.

## Sources of truth

- **The model mapping** is `margaret-hamilton/models.yaml`. It is the only list of models. Read it first at launch, every time, and never work from memory or from a list copied into another file. Do not edit it. Its rules for choosing engineers' models do not apply here, and you do not read them to pick the lead's model.
- **The live catalog** is `orchestrator_capabilities`. It says what can run now. Each entry in its `providers` list has a `providerInstanceId`, a `driverKind`, a `constraints` list and `models`, and each entry in `models` has an `id`. It has no field called `provider`. Its top-level `inheritedProviderInstanceId` names the instance you are running on, and `inheritedModel` names your own model, which you never use for the lead.

## Steps

1. **Pick the request.** Work through these in order and stop at the first that applies.
   - **The owner's explicit choice.** If the owner named a model, a provider, a tier or an effort, that is the request. It wins over the default. Do not upgrade, downgrade or second-guess it. A provider alone means its Opus tier. A tier alone means that tier on the lead provider chosen below. A model name must tie to exactly one id the mapping lists, through the `cells` entry or the id itself, or step 2 fails.
   - **The configured lead provider.** If the owner has configured a provider instance for the lead in their instructions, that instance is the lead provider. The request is its Opus tier.
   - **The current configured instance.** Otherwise call `orchestrator_capabilities` and take `inheritedProviderInstanceId`. That instance is the lead provider, and the request is its Opus tier. Take the instance only. Do not take `inheritedModel`, its tier or its options, and do not pass anything to the new thread by inheritance.
   - **Stop at step 4** if no instance can be named (the field is absent or empty), if two of the sources above name different instances, or if no instance is configured and `orchestrator_capabilities` cannot be called.
2. **Read the ids from the mapping.** Find the one provider in the mapping whose `t3` block has `providerInstanceId` equal to the lead provider instance, character for character. Where the owner named a provider by its name, find it by `name` or `cells` and take its `providerInstanceId`. From that block take the exact ids under `models` for the requested tier or model. If no provider matches, more than one matches, the provider has no `t3` block, or the block lists no id for it, stop at step 4. Never turn a name in a `cells` entry into an id, and never match an instance by its `driverKind`.
3. **Resolve them live.** Use the catalog you already hold, or call `orchestrator_capabilities` now. The `providers` entry must have `providerInstanceId` equal to the mapping's, and its `constraints` must not say the instance is disabled. The id must equal one of that entry's `models[].id`, character for character. Another instance that lists the same id does not count. If the short list does not show it, call again with `search` set to the id, and once more set to the instance id. If a tier alone was requested and it lists several ids, use the first that resolves and say which.
4. **Stop on any mismatch.** Do not launch. Tell the owner which part failed: no instance could be named or two sources disagree, the mapping has no provider with that `providerInstanceId`, the mapping has no `t3` block, the mapping lists no id for that tier, the instance is missing or disabled live, or the id is missing live even after search. Name the value you looked for. Give your recommendation before anything is launched, for example: name the provider the owner wants, pick a model the catalog does list, ask the owner to update the mapping through a pull request, or wait until the provider is available. Never substitute another model, another version of the same model, another tier or another provider, even when one is live. Never guess an id from a name, and never fall back to your own model or to the instance's other models.
5. **Launch with an explicit selection.** Call `t3_thread_launch` with `modelSelection` holding three values, each from the live entry that step 3 matched:
   - `provider`: that entry's `driverKind`.
   - `instanceId`: that entry's `providerInstanceId`.
   - `model`: the matched `models[].id`.

   Pass it even when your own model is already the right one, because omitting it inherits your model. Pass `options` only when the owner named an effort, using the mapping's `effortOption` as the option name. The message says to use the margaret-hamilton skill and names the two deliverables. It carries no handoffs and no model advice. Use the owner's project and workspace, and say if you had to assume one.
6. **Check what ran.** Take the first `runId` from the launch record. Call `t3_thread_read` for the new thread with `runLimit` set high enough to include it. Find the entry in `recentRuns` whose `runId` equals that value, and compare its `providerInstanceId` with the `instanceId` you passed and its `executedModel` with the `model` you passed.
   - Both equal: say the thread started on that model and that you checked the run record.
   - Either differs: say so, quoting both values. Do not call it a success, do not relaunch and do not stop the thread. Recommend the next step and let the owner choose.
   - No matching `runId`, or a missing field: say the execution could not be verified, and what you did check. Never report that requested equals executed without the record.
7. **Report.** Give the thread by its link, the instance and model you requested, the instance and model the run record shows, and anything unverified.

## Simulated tests

`references/evaluation.md`, case D, tests these steps against scripted tool records. Nothing in it launches a real thread.
