# Provider selection

Draw once per new lead, engineer or reviewer thread. Keep that choice through planning, approval and launch. Honour the owner's explicit provider, model, tier, effort and budget constraints.

1. Match the tier in [models.yaml](../models.yaml) against `orchestrator_capabilities`. Use enabled instances that can run the task. Match `models` by exact ID. For `catalogLabels`, search the same instance for the exact label and take its live ID only if the match is unique. Check shortened catalogs before ruling a model out. If the owner requested a specific model and it cannot be resolved, stop and report it.
2. Give each eligible provider one entry, regardless of model count or previous draws. Run the command below with the eligible instance IDs. If none qualify, report what is missing and recommend a remedy.
3. Within the drawn provider, prefer an available `preferFor` match for those tasks. Otherwise use the first eligible model in table order. Match effort suffixes for models that encode effort in their IDs. Otherwise use the catalog's effort option. If the default effort is unavailable, use the nearest supported level and report it. Reserve `max` for explicit requests.
4. Pass the instance ID and model ID explicitly. For a lead set `provider` from `driverKind` and `instanceId` from `providerInstanceId`. For a delegation set `target.providerInstanceId`. Pass only options advertised for that model. Include the provider and model alongside the thread link. Report a failed launch without redrawing.

Example draw when all three providers qualify, using Python's standard library:

```sh
python3 -c 'import secrets, sys; print(secrets.choice(sorted(set(sys.argv[1:]))))' antigravity claudeAgent codex
```
