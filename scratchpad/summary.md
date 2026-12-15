## 1. Agents

The four existing engineering skills cover the work, with one new agent. The scratchpad doc names about eight more roles; I folded each into the existing skills as a handoff kind or a tier choice.

| Agent | Status | What it needs |
| --- | --- | --- |
| wernher-von-braun | Stub | Complete it: it writes ARCHITECTURE.md, modules.yaml, decision records and the build plan Margaret Hamilton consumes. |
| margaret-hamilton | Working | Keep. Add an approval gate: before dispatching anything, she sends you a summary of the PR breakdown and revises it until you approve. Move the handoff format, model ids, the two-failure limit and tracking into scripts. |
| scotty | Working, marked "example file only" | Keep as the only agent that changes code. It also takes the platform, test-writing, codemod and proof tasks. |
| code-reviewer | Example only | Rewrite with a narrow scope: it gets the CI results and checks only what tools cannot. |
| christian-wolff (new) | Does not exist | You start it by hand each week; it reads all projects and changes nothing. It turns tool findings into cleanup tasks for Margaret Hamilton and questions for you. |

Where content goes:

- SKILL.md: role, inputs, outputs, workflow and judgment calls, under a word limit.
- references/: anything needed at only one step or for one handoff kind, such as templates and decision tables.
- scripts/: anything a tool answers the same way every time.
- Schemas for formats two skills share (handoff, report, review findings, tracker): in the folder of the skill that writes them.
- Enforcement: only GitHub (ruleset, required CI checks), the agent's harness (tool limits, pre-tool hooks) and T3. Scripts and git hooks can be skipped. Hooks are built for Claude Code first; agents/HOOKS.md explains how to port them to Codex CLI, Gemini CLI and Antigravity, which all support blocking pre-tool hooks.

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

1. Standards location: decided. A separate engineering-standards repo, created when the first project needs shared configs.
2. How skills reach shared files: decided. Each shared file lives in the folder of the skill that owns it. Solve a file two skills truly need when it appears.
3. Dispatch as a script: decided. No script. A Claude PreToolUse hook on delegate_task runs validate-handoff.
4. Run records and metrics: decided. A separate store with a lightweight dashboard, in its own repo or tool. Not part of this plan.
5. The auditor: decided. Named christian-wolff. You start the weekly audit by hand; no scheduled run.
