## 1. Agents

The four existing engineering skills cover the work, with one new agent. The scratchpad doc names about eight more roles; I folded each into the existing skills as a handoff kind or a tier choice.

| Agent | Status | What it needs |
| --- | --- | --- |
| wernher-von-braun | Stub | Complete it: it writes ARCHITECTURE.md, modules.yaml, decision records and the build plan Margaret Hamilton consumes. |
| margaret-hamilton | Working | Keep. Add an approval gate: before dispatching anything, she sends you a summary of the PR breakdown and revises it until you approve. Move the handoff format, model ids, the two-failure limit and tracking into scripts. |
| scotty | Working, marked "example file only" | Keep as the only agent that changes code. It also takes the platform, test-writing, codemod and proof tasks. |
| code-reviewer | Example only | Rewrite with a narrow scope: it gets the CI results and checks only what tools cannot. |
| auditor (new) | Does not exist | Runs on a schedule across projects, read-only. It turns tool findings into cleanup tasks for Margaret Hamilton and questions for you. |

Where content goes:

- SKILL.md: role, inputs, outputs, workflow and judgment calls, under a word limit.
- references/: anything needed at only one step or for one handoff kind, such as templates and decision tables.
- scripts/: anything a tool answers the same way every time. The sentence leaves the skill in the same PR that adds the tool.
- contracts/ (top level): formats two skills share, as schemas: handoff, report, review findings, tracker.
- Wrappers, hooks and the GitHub ruleset: anything that must be enforced, not requested.

The blueprint has a table per agent with the specific files.

## 2. Artifacts and processes

Required in every project, supplied by a template:

- AGENTS.md: short, includes the shared file and adds only project facts.
- ARCHITECTURE.md: purpose and non-goals, core types, modules, critical paths, invariants, concurrency, external interfaces, decisions. You approve core types, modules, critical paths and invariants.
- modules.yaml: each module's folder, entry file and permitted imports, plus flags that switch on extra checks. Boundary checks are generated from it.
- Plan and tracking: docs/adr/, plans/\<name\>.md and tracker.json.
- Configs: each extends a shared standards package at a fixed version, with a one-line CI file calling a shared workflow.
- Standard commands: the same names everywhere (lint, typecheck, test, check:fast, check:full and so on), so done checks are identical across projects.
- Change control: codemods/, deprecations.yaml with removal dates, baseline files that may only shrink, and CHANGELOG.md.

Property tests, mutation scores, TLA+ specifications, service contracts, tracing and proofs are opt-in, triggered by a flag in modules.yaml or a fact about the project. The scratchpad doc treats them more like defaults.

In the feature flow, you approve twice before any code is written: von Braun's design, then Margaret Hamilton's PR breakdown.

The processes are feature flow, migration, deprecation, weekly audit, standards release, skill change, and a monthly pass that moves skill rules into tools.

The blueprint also covers a six-phase build order and eight gaps in the current repo. Three examples of the gaps:

- The README table lists 2 of 5 skills.
- The handoff format exists only as prose in Margaret Hamilton's skill, so Scotty cannot check it.
- Her wrapper blocks Write and Edit, so tracker.json must be changed through a script.

## Decisions for you

1. Standards location: I recommend a separate engineering-standards repo, because it is installed by version while agent-skills is linked live. The alternative is standards/ inside agent-skills, which means one less repo.
2. How skills reach shared files: skills are linked one folder at a time, so ../contracts/ is unreliable. I recommend an install.sh that puts the top-level scripts on PATH.
3. Dispatch as a script: this only works if T3 offers delegate_task outside the agent's own tools. I could not tell from the repo.
4. Run records and metrics: I recommend one store outside the project repos, so metrics cover all projects.
5. The auditor: its name and what triggers its schedule are yours to pick.
