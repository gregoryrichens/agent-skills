# Agent-skills blueprint

Input for Margaret Hamilton. It answers two questions:

1. Which agents must exist, and what goes in each skill file, its references and its scripts?
2. Which artifacts and processes must exist in every project, and what do they contain?

Source: `scratchpad/Michelin Kitchen Learnings.md` and the current repo. Where an existing skill is adequate, this blueprint extends it and does not add a new one.

## 1. Design rules

Every later section applies these six rules.

1. **Enforce where the agent can't skip it.** Only GitHub (ruleset, required CI checks), the agent's harness (tool limits, pre-tool hooks) and T3 enforce. Scripts and git hooks only make a rule easier to follow. Keep an instruction in `SKILL.md` until GitHub, the harness or T3 stops the agent breaking it. Then delete it.
2. **Skills hold judgment only.** Each judgment instruction that stays in a skill needs an eval that shows it changes the result.
3. **One write path.** Every code change goes handoff → Scotty → done checks → review → human merge. No other agent opens a code PR, including for cleanup and audits.
4. **Reference, never copy.** Projects extend shared configs at a fixed version. A paragraph that appears in two places has no owner.
5. **Formats shared by two agents are schemas.** The handoff, the report and the review findings each have one schema and one validator.
6. **A new agent needs a reason a handoff cannot supply.** The reason is a different authority (what it may write), a different trigger (you start it, not a handoff), or a need for independence. A different topic is not a reason: that is a handoff `kind`.

## 2. Agents

### 2.1 Roster

Four existing skills cover the work. One new agent is needed.

| Agent | Status today | Role | May write |
| --- | --- | --- | --- |
| `wernher-von-braun` | Stub ("to complete later") | Architect. Designs, and writes the design artifacts and the build plan. | Design docs only |
| `margaret-hamilton` | Working | Lead. Splits a build plan into PRs, sends you a summary for approval, then writes handoffs, dispatches, tracks. | Nothing in the repo (tracker through a script) |
| `scotty` | Working, but marked "example file only" | Engineer. The only agent that changes code. | Code, inside the handoff scope |
| `code-reviewer` | Example only | Reviewer. Checks what tools cannot. | Review findings only |
| `christian-wolff` (new) | Does not exist | You start it by hand; it reads all projects. Triages tool findings into cleanup tasks for Margaret Hamilton and questions for you. | Findings reports and task files only |
| You | | Decide everything in section 2.7, and merge. | |

`chief-of-staff` is not an engineering agent and is out of scope.

### 2.2 Roles from the source doc that should not be agents

The source doc names about eight more roles. Each is covered by the roster and a handoff `kind`.

| Role in the source doc | Use instead | Why |
| --- | --- | --- |
| Platform agent | Scotty tasks on the standards repo, dispatched by Margaret Hamilton | Same authority and same write path as any other code change |
| `sdet` agent | Scotty with `kind: tests`, in a fresh worktree, with a handoff written from the spec | Independence comes from the context, not the persona. Make it a skill only if evals show Scotty's tests are weaker. |
| Haiku agent that turns a failing seed or surviving mutant into a test | Scotty at Haiku tier | Fully specified task; `model-selection.md` already routes it |
| Proof or specification specialist | Scotty at Opus tier with `kind: proof`; von Braun writes TLA+ rules | Tier choice, not a new role |
| Security scan agent, flag cleanup agent, rule-proposal agent | Modes of `christian-wolff` | Same trigger, same read-only authority |
| On-call agent, release manager | Defer until a project runs in production | No current need; later also `christian-wolff` modes |

### 2.3 Where each kind of content goes

| Question about a piece of content | Put it in |
| --- | --- |
| Would a tool give the same answer every time? | Write it as a script in `scripts/`. Keep the instruction in `SKILL.md` until GitHub, the harness or T3 stops the agent breaking it. |
| Does the agent need it on every run? | `SKILL.md`: role, inputs, outputs, workflow steps, the judgment calls. Enforce a word limit. |
| Does the agent need it at one step, or for one handoff kind? | `references/`, named at that step |
| Do two skills use it? | The folder of the skill that writes it |
| Must it be enforced, not requested? | The GitHub ruleset and required CI checks; tool limits and pre-tool hooks in `agents/claude/<name>.md` |

### 2.4 Each agent in detail

#### wernher-von-braun (complete the stub)

| Part | Content |
| --- | --- |
| `SKILL.md` | Inputs: your brief; questions from the lead. Outputs: `ARCHITECTURE.md`, `modules.yaml`, decision records, the build plan that Margaret Hamilton takes as input. Workflow: brainstorm; give options with trade-offs and one recommendation; write the architecture from the template; derive the module map; get your approval on the sections only you can decide; write the build plan; answer a lead's question by amending the design, not ad hoc. Anti-patterns: writes no product code, does not approve his own proposals. |
| `references/` | `architecture-template.md` (sections in 3.2). `build-plan-template.md`. `adr-template.md`. `assurance-levels.md`: the table that decides when a module needs property tests, mutation scores, a specification or a proof. |
| `scripts/` | `check-architecture`: required sections exist, critical-path ids are unique, "Concurrency: yes" has a spec file. `validate-modules`: schema, folders exist, no dependency cycles. |
| Existing | `scripts/check-changelog.sh` is not named in the skill. Move it to the standards repo as a release check; it does not belong to the architect. |

#### margaret-hamilton (keep; move format rules to tools)

| Part | Content |
| --- | --- |
| `SKILL.md` keeps | Split into PRs, choose tier, write handoff, dispatch, track, notify, revise. |
| `SKILL.md` adds: approval gate | After splitting and choosing tiers, and before any dispatch, send you a plan summary: each PR's id, goal, module, kind, tier and dependencies, plus open questions. Revise it until you approve. Dispatch nothing without your approval. Ask again if the plan changes in scope later. |
| `SKILL.md` adds (a line each) | Read `ARCHITECTURE.md` and `modules.yaml` first. One module per PR where possible. Copy the relevant core types into Context. Pick the handoff `kind`. Count matches before choosing codemod or hand edits. A migration plan ends with a removal PR. Declare new packages in the handoff. Accept a christian-wolff task file as input. |
| `references/` | `model-selection.md` (existing): keep the tier criteria, generate the provider table from `models.yaml`. New `plan-summary-template.md`: the summary's format. New `handoff-kinds.md`: what `feature`, `fix`, `codemod`, `migration`, `tests`, `rewrite`, `cleanup` each require. |
| `scripts/` | `validate-handoff` (schema, files inside the module, required done checks per kind). `escalate` (one step up, stop at two failures, never down). `tracker` (the only way to change `tracker.json`; rejects status changes that are not permitted). `render-models`. `count-pattern` (ast-grep match count). |
| Leaves `SKILL.md` once the tool exists | Handoff section order, model id lookup, the two-failure limit, the status list. |
| Existing | `agents/claude/margaret-hamilton.md` already blocks Write and Edit. Keep it. This is why the tracker must be a script she runs. |
| Harness hook | In `agents/claude/margaret-hamilton.md`: a `PreToolUse` hook on `delegate_task` runs `validate-handoff` and blocks a failing handoff. |

#### scotty (keep; remove the "example file only" mark)

| Part | Content |
| --- | --- |
| `SKILL.md` keeps | Save the handoff, get the branch, read the review, work in scope, reread, run done checks, push, report. |
| `SKILL.md` adds (a line each) | Fast checks while working, full checks before push. Run the autofix before fixing by hand. Dead code or refactors outside scope go in the report, not the diff. No package that the handoff does not declare. |
| `references/` | One short file per kind that needs a method, read only for that kind: `codemod.md` (ast-grep rule plus rule test), `tests.md` (write from the spec, not the code), `rewrite.md` (differential check before removal). |
| `scripts/` | `install-hooks` (pre-commit and pre-push in the worktree; a convenience, not enforcement). `run-done-checks` (reads the handoff, runs each check, writes the report in the report schema). |
| Leaves `SKILL.md` once enforced | Committing the handoff (CI check); editing "do not touch" files (`PreToolUse` hook on file edits); force-push (ruleset). The `git add` rule and pushing with failed checks stay: git hooks can be skipped. |
| Harness hook | In `scotty/SKILL.md` frontmatter, because T3 starts him from the skill, not a wrapper: a `PreToolUse` hook on file edits blocks `do_not_touch` paths. Bash can still write files, so it narrows the gap without closing it. |

#### code-reviewer (rewrite the example with a narrow scope)

| Part | Content |
| --- | --- |
| `SKILL.md` | Inputs: the diff, the CI results, the handoff, `ARCHITECTURE.md`. Does not repeat what CI checked. Outputs: findings in the review schema, most severe first, and a verdict. For a codemod PR, review the rule and its tests, not the whole diff. |
| `references/review-checklist.md` | Judgment items only: states that should be impossible but are not (groups of true/false fields, `string` where a fixed list belongs); an interface that is no simpler than the code behind it; logic that copies code another module owns; a test that would still pass if the change were reverted; a snapshot change that is not correct; a decision whose reason is missing. Remove secrets, formatting and lint items: tools own them. |
| `scripts/` | `review-context` (collects diff, CI status and handoff). `validate-review` (schema). |
| New wrapper | `agents/claude/code-reviewer.md`, read-only. |

#### christian-wolff (new)

| Part | Content |
| --- | --- |
| `SKILL.md` | Input: the output of the `audit` script for each project. Outputs: one findings report per project; a task file per cleanup, for Margaret Hamilton; a list of uncertain items for you. Workflow: run the script; if nothing refers to an item, write a cleanup task; if a tool cannot see all users (runtime lookup, public API), ask you; never fix anything. |
| `references/` | `triage.md` (certain or uncertain). `rule-proposal.md` (template for a draft lint rule from repeated review comments). `skill-audit.md` (mark each skill line "tool" or "judgment"). |
| `scripts/` | `audit`: conformance to standards, dead code against the baseline, deprecations past their date, stale feature flags, ruleset present, known security problems, licenses, merged branches. `cluster-review-comments`. |
| New wrapper | `agents/claude/christian-wolff.md`, read-only. |

### 2.5 Shared parts of the repo, owned by no single skill

| Path | Content |
| --- | --- |
| Schemas, in the owner's folder | `margaret-hamilton/`: `handoff.schema.json`, `tracker.schema.json`, `models.yaml`. `scotty/`: `report.schema.json`. `code-reviewer/`: `review.schema.json`. |
| `lib/` | Code two skills need, imported through the script's resolved path. Today `handoff.py`: frontmatter reading and path matching, used by `validate-handoff`, `scope-guard` and `check-scope` |
| `scripts/` (top level) | `check-skills`, `install.sh` (replaces the README shell loops; checks that required tools exist) |
| `agents/HOOKS.md` | Each hook, what it enforces, and how to port it. Hooks are built for Claude Code first. Codex CLI and Antigravity have `PreToolUse` and Gemini CLI has `BeforeTool`; all can block a call, so each hook's script is reused and only the config differs. T3 runs the real CLIs, so each CLI's own hooks apply. |
| `evals/` | `tasks/<name>/` (fixture repo, handoff, scoring script), `run.py`, `coverage.yaml` (skill section → eval task), `results/` |
| `tests/` | Tests for every script; sample handoffs; an end-to-end run on a sample app |
| `.github/workflows/lint-and-test.yml` | `check-skills`, the validators on the samples, shellcheck, prose lint, tests |

`check-skills` fails on: an HTML comment or "example file only" in a skill; a skill missing from the README table; a script that its skill does not name; a paragraph repeated in two skills; a skill over the word limit; a folder name that differs from `name:`.

### 2.6 The handoff contract

The handoff is the main interface, so fix its format first. Recommended: one `HANDOFF.md` with YAML frontmatter for the fields that tools read and Markdown for the prose. This keeps Scotty's current "save as `HANDOFF.md`" step.

| Frontmatter field | Purpose |
| --- | --- |
| `id`, `kind` | PR id; `feature`, `fix`, `codemod`, `migration`, `tests`, `rewrite` or `cleanup` |
| `tier`, `model`, `effort`, `why` | Today's `Tier:` line |
| `module`, `cross_module_reason` | From `modules.yaml`; the reason is required if files are outside the module |
| `files.create`, `files.modify`, `files.do_not_touch` | Scope; Scotty's `PreToolUse` hook reads `do_not_touch` |
| `branch`, `base` | As today |
| `new_dependencies`, `may_update_snapshots`, `risk` | Default empty, `false`, `normal` |
| `done_checks.fast`, `done_checks.full` | Exact commands; `run-done-checks` runs them |

Body: Goal, Context, Constraints.

### 2.7 Decisions that stay with you

No agent takes these: which standards and lint rules exist; which combinations of data are not permitted; where module boundaries go; whether to do a migration; whether code is unused when tools cannot see all users, and any deletion of a public API; whether a new library is worth it; which user paths are critical; whether a changed snapshot is correct; which invariants hold and what happens when one breaks; which access and secrets an agent gets; which CI checks are required; what an eval measures; the PR breakdown of each build plan, before anything is dispatched; every merge.

## 3. Artifacts and processes in every project

### 3.1 Required in every project

A project template supplies all of these, so a new project starts with them.

| Artifact | Content | Owner |
| --- | --- | --- |
| `AGENTS.md` | Short. Includes the shared file from the standards repo, then only project facts: purpose, the command names, pointers to the files below. | You |
| `ARCHITECTURE.md` | Sections in 3.2 | von Braun; you approve |
| `modules.yaml` | Fields in 3.3. The boundary checks are generated from it. | von Braun; you approve |
| `docs/adr/` | One short record per design decision: context, choice, reason, what it replaces | von Braun |
| `plans/<name>.md` and `tracker.json` | The build plan and the status of each PR in it | von Braun; Margaret Hamilton through `tracker` |
| Config files that extend the standards | Type checker, linter, formatter, dead-code tool, `renovate.json`, `.pre-commit-config.yaml`. Each extends the shared version and adds only local exceptions. | Scotty tasks |
| `mise.toml` | Fixed tool versions and the standard commands | Template |
| CI file | One line that calls the shared reusable workflow at a fixed version | Template |
| `codemods/` and `sgconfig.yml` | ast-grep rules with a test for each | Scotty |
| `deprecations.yaml` | Item, replacement, date deprecated, removal date, the rule that finds it | Margaret Hamilton |
| Baseline files | Known dead-code findings and the count of lint suppressions. They may shrink, never grow. | `audit` script |
| `CHANGELOG.md` | One entry per release; `check-changelog.sh` checks it | Scotty |

Standard commands, the same names in every project so done checks are the same everywhere: `lint`, `format:check`, `typecheck`, `test`, `test:integration`, `test:e2e`, `deadcode`, `check:fast`, `check:full`.

### 3.2 `ARCHITECTURE.md` sections

| Section | Content | Needs your approval |
| --- | --- | --- |
| Purpose and non-goals | What the system does and what it will not do | |
| Core types | The main data, the permitted states of each, and the combinations that are not permitted | Yes |
| Modules | One line per module; `modules.yaml` is the authority | Yes |
| Critical paths | Each user path that must not break, with an id. Each id needs a tagged end-to-end test. | Yes |
| Invariants | What must always be true, and what the system does when one breaks: stop, retry or continue safely | Yes |
| Concurrency | Yes or no. Yes requires a file in `specs/`. | |
| External interfaces | Services and APIs used or offered, with a link to each contract | |
| Decisions | Links to `docs/adr/` | |

### 3.3 `modules.yaml` fields

| Field | Meaning |
| --- | --- |
| `name`, `path`, `job` | The module, its folder and its one-line purpose |
| `public` | The entry file. Other modules import only from it. |
| `may_use` | The modules it can import |
| `critical` | Adds a mutation check to handoffs that change it |
| `input_boundary` | Takes outside input. Handoffs that change it need a property or fuzz check. |
| `spec` | Path to its specification. A PR that changes the module and not the spec gets a warning. |
| `assurance` | `contracts` or `proof`, for the few modules that need it |

### 3.4 Shared by reference, in one standards repo

Recommendation: a separate `engineering-standards` repo, not `standards/` inside agent-skills. It is installed as a versioned package and its workflow is called by version; agent-skills is linked live into your home directory. The two have different release needs.

| Content | Notes |
| --- | --- |
| Base configs for each language in use | Strict mode on. Lint rules forbid type-checker escapes, comments that switch the linter off, deep imports, and direct use of the clock and random numbers. Each lint message says how to fix the problem. |
| Reusable CI workflow | Lint, typecheck, tests, boundary check, dead code against the baseline, suppression count, `check-conformance`, `check-new-deps`, security and license scans, the handoff-not-committed check, snapshot approval label |
| `rulesets/default.json` and `apply-rulesets` | Required checks, no force-push, no bypass for bots |
| `gen-boundaries` | Writes the boundary config for each language from `modules.yaml` |
| `dependencies.yaml` | Approved and forbidden packages for each language |
| Shared codemod rules and deprecations | Apply to all projects when they update |
| Shared `AGENTS.md`, Renovate preset, git hooks, project template | |

Start with the languages your projects use. Add a language pack when a project needs it.

### 3.5 Required only when a module or project calls for it

`assurance-levels.md` decides these. They are not defaults.

| Trigger | Adds |
| --- | --- |
| `input_boundary: true` | Property tests or fuzzing, `tests/fuzz/corpus/`, nightly fuzz run |
| `critical: true` | Mutation score minimum on changed files; weekly full run |
| Project has snapshot tests | Fixed clock and seed helpers; the approval label |
| Project has services that call each other | `contracts/` with tests for both sides |
| `kind: rewrite` | Differential test of old against new before removal |
| "Concurrency: yes" | `specs/*.tla`, checked in CI |
| Project runs in production | Tracing, feature flags, `monitors.yaml`, stale-flag check, `risk: high` requires a flag |
| `assurance: contracts` or `proof` | Contract library and solver checks; Lean. Lowest priority. |

### 3.6 Processes

| Process | Steps |
| --- | --- |
| Feature | Brief → von Braun updates the design → you approve → build plan → Margaret Hamilton splits it into PRs → she sends you a plan summary, revised until you approve → her handoffs (validated) → Scotty → CI → code-reviewer → you merge → report added to metrics |
| Migration | Count matches. Over 5: PR 1 adds the codemod and its tests; then one PR per module applies it; then one PR for what it could not change; last, a removal PR whose done check proves the old pattern is gone. |
| Deprecation | Entry with a removal date. Warning before the date, CI error after it. |
| Weekly audit | You start christian-wolff → it runs `audit` and triages → task files to Margaret Hamilton, questions to you |
| Standards release | New version → Renovate opens a PR in each project → failures become christian-wolff findings |
| Skill change | A PR that changes a `SKILL.md` runs the evals. A PR that changes `model-selection.md` links eval results. |
| Rule to tool | Monthly: christian-wolff marks skill lines "tool" or "judgment" and lists instructions that evals show make no difference. You choose what to move or delete. |
| Ratchets | Dead-code baseline, suppression count and snapshot changes can only move in the safe direction without your approval. |

## 4. Build order

Each phase works without the next.

1. **Contracts and repo checks.** Handoff schema and `validate-handoff`; `check-skills`; CI for agent-skills; fix the gaps in section 5.
2. **Architect.** Complete von Braun, with the architecture template, `modules.yaml` schema and build-plan template. Margaret Hamilton reads them.
3. **Standards repo and template.** Base configs, reusable workflow, ruleset, hooks, standard commands. Then remove the matching sentences from Scotty and Margaret Hamilton.
4. **Reports and evals.** Report schema, `run-done-checks`, metrics file, `evals/`. Rewrite code-reviewer against evals.
5. **christian-wolff.** `audit` script and the skill. Deprecations, dead-code baselines, codemods.
6. **Optional rigor.** Section 3.5, one trigger at a time, as a project needs it.

## 5. Gaps in the current repo

| Gap | Fix |
| --- | --- |
| README table lists 2 of 5 skills | Generate the table; `check-skills` enforces it |
| `scotty` and `code-reviewer` carry "example file only", but Margaret Hamilton dispatches to Scotty today | Finish Scotty first; remove the mark |
| `wernher-von-braun` is a stub, and its one script is unrelated and not named | Phase 2 |
| The handoff format exists only as prose in Margaret Hamilton's skill; Scotty cannot check it | Phase 1 |
| The source doc has Margaret Hamilton keep `tracker.json`, but her wrapper blocks Write and Edit | `tracker` script |
| Margaret Hamilton says "use only anthropic models"; the source doc assumes evals on each provider | Keep the limit until phase 4 gives results for each provider |
| The model table is written by hand | `models.yaml` and `render-models` |
| `.gitignore` ignores `scratch/`, but the folder is `scratchpad/` | Change one of them |

## 6. Open decisions for you

1. **Standards location.** Decided: a separate repo, created when the first project needs shared configs.
2. **How skills reach shared files.** Decided: each shared file lives in the folder of the skill that owns it. Code that two skills need lives in the top-level `lib/` (today `lib/handoff.py`: reading a handoff and matching paths against it). A script imports it through its own resolved path, `Path(__file__).resolve().parents[2] / "lib"`, which follows a symlinked install back into the repo. Skills are therefore installed by symlink from a clone, never copied one folder at a time.
3. **Dispatch as a script.** Decided: no script. A Claude `PreToolUse` hook on `delegate_task` runs `validate-handoff`.
4. **Where run records and metrics live.** Decided: a separate store with a lightweight dashboard, in its own repo or tool. Not part of this plan.
5. **The auditor.** Decided: named christian-wolff. You start the weekly audit by hand; no scheduled run.
