# Provider selection

Every new thread gets an independent draw. Honour the owner's explicit provider, model, tier, effort and budget constraints.

1. Match the tier in [models.yaml](../models.yaml) against `orchestrator_capabilities`. Use enabled instances that can run the task. Match `models` by exact ID. If an instance reports `omittedModels`, call `orchestrator_capabilities` again with `search` for the model before ruling it out. If the owner requested a specific model and it cannot be resolved, stop and report it.
2. Give each eligible provider one entry, regardless of model count or previous draws. Run the command below with the eligible instance IDs. If none qualify, report what is missing and recommend a remedy.
3. Within the drawn provider, use the first eligible ID listed under `models`. When an effort is set, pass it through the option named by that provider's `effortOption`; when none is, set no effort option. If the default effort is unavailable, use the nearest supported level and report it. Reserve `max` for explicit requests.
4. Pass the instance ID and model ID explicitly. For a lead set `provider` from `driverKind` and `instanceId` from `providerInstanceId`. For a delegation set `target.providerInstanceId`. Pass only options advertised for that model. Include the provider and model alongside the thread link. Report a failed launch without redrawing.

Example draw when all three providers qualify, using Python's standard library:

```sh
python3 -c 'import secrets, sys; print(secrets.choice(sorted(set(sys.argv[1:]))))' antigravity claudeAgent codex
```
