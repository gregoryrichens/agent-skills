# Michelin Kitchen Learnings

Dec 7, 2026 · @Greg

## About this doc

This doc records how to apply the ideas from Lauren Tan's list of agent techniques to the Michelin Kitchen: the agent-skills repository, deployed with T3 across more than one model provider. Entries are grouped by the item and bullet of the list. The doc grows as we work through each item.

## Item 1, bullet 1 (types): which agents do the work

In an engineering organization, three groups usually share this work. A staff engineer or tech lead sets the rules. A platform team builds the shared configs, CI checks and project templates, and sends updates to each project. The engineers who own each part of the product design its data, and the tech lead reviews the most important designs.

In the kitchen, each of these roles goes to an agent or to you:

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Staff engineer who sets the standards | You. An agent can research and write drafts, but you decide. | Judgment |
| Platform team | A new agent, or Scotty tasks from Margaret Hamilton, that maintains `standards/` and sends updates to each project | Mostly deterministic. Sonnet or Haiku tier. |
| Architect who designs the core data | von Braun. `ARCHITECTURE.md` gets a required section, "Core types", that lists the main data and its permitted states. | Judgment |
| Tech lead who sends the design to the work | Margaret Hamilton. She copies the relevant core types into the Context section of each handoff, so Scotty does not invent his own. | Judgment, in a fixed format |
| Code reviewer | code-reviewer. It looks only for problems that tools cannot find, for example a new group of true/false fields that can conflict, or plain `string` where a fixed list of values belongs. | Judgment. Needs evals. |
| Platform team audit | A scheduled agent that checks each project against the standards each week and opens a PR when a project does not conform | Mostly deterministic |

Agents cannot fully take over one decision: which combinations of data are not permitted. That needs knowledge of the product. von Braun can propose the core types, but you must approve them.

## Item 1, bullet 1 (types): the same standards in every project

Each project must use the shared standards by reference, not by copy. A copy goes out of date. A reference stays current.

1. **One source.** Keep the shared configs in one place: `standards/` in agent-skills, or a separate repository such as `engineering-standards`. Publish it as a package, so that each project installs a specific version. For TypeScript, use a private npm package. For Python, use a dependency from git.
2. **Projects extend the configs.** Most tools can read a base config and add to it:
   - `tsconfig.json`: `"extends": "@you/standards/tsconfig.base.json"`
   - ESLint: import the shared config from the package.
   - Ruff: `extend = "<path to shared file>"`. Ruff accepts a file path, not a URL.
   - Pyright: `"extends"` in `pyrightconfig.json`.
3. **One shared CI workflow.** A GitHub reusable workflow is a CI file that many repositories can run. Each project's CI has one line, for example `uses: you/engineering-standards/.github/workflows/checks.yml@v1`. All projects run the same lint and type checks, and a change to the workflow reaches all of them.
4. **A conformance check.** `check-conformance` runs in the shared workflow. It fails if the project does not extend the shared configs, if strict mode is off, if the project switches off a forbidden rule, or if it has exceptions that are not on the permitted list.
5. **The same commands in each project.** A template for new projects gives each one the same script names: `lint`, `typecheck` and `test`. Margaret Hamilton can then write the same done checks for each project. The handoff schema can also require `lint` and `typecheck` in `done_checks`.
6. **Updates without manual work.** When you release a new version of the standards, Renovate or Dependabot opens an update PR in each project. These tools do this automatically. The scheduled audit agent fixes the projects where the update fails.

Related rule: forbid type-checker escape hatches (`any`, `as`, `@ts-ignore`, `# type: ignore`) with lint rules, not with lines in a prompt. Also forbid comments that switch the linter off, and protect the config files from changes in agent PRs.

## Item 1, bullet 2 (modules and boundaries): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Architect who decides the boundaries | von Braun. `ARCHITECTURE.md` gets a required section, "Modules": each module, its job, its interface and the modules it can use. You approve it. | Judgment |
| Module owners | No agent owns a module over time. The module list does this job: Margaret Hamilton gives each PR one module where possible, and the handoff marks the other modules as `do_not_touch`. | Judgment, in a fixed format |
| Engineers who refactor | Scotty, only inside the scope of the handoff. A large refactor gets its own PR, which Margaret Hamilton creates. Scotty must not add a refactor to a feature PR. | Judgment |
| Platform team that enforces boundaries | A platform agent, or a Scotty task, that turns the module list into boundary-check configs for each language | Deterministic |
| Tech lead who plans refactors | A scheduled audit agent. It runs a duplicate-code detector and reports where modules break their boundaries or become too large. You or Margaret Hamilton choose what to fix. | Detection is deterministic. The choice is judgment. |
| Code reviewer | code-reviewer. It checks if a new interface is simpler than the work behind it, and if new code copies logic that already has an owner. | Judgment. Needs evals. |

Agents cannot fully take over one decision: where the boundaries go. That needs knowledge of the product. von Braun can propose the boundaries, but you must approve them.

The same roles apply to agent-skills. Each skill is a module, and `contracts/` owns the rules that more than one skill uses.

## Item 1, bullet 2 (modules and boundaries): the same structure in every project

Each project keeps its module boundaries in one file that tools can read. The checks come from that file, so they always match the design.

1. **A module map in each project.** `modules.yaml` lists each module with its name, folder and job; its public files (the only files that other modules can import); and the modules that it can use. von Braun writes it from `ARCHITECTURE.md`, and you approve it.
2. **Generate the boundary checks from the map.** A script in `standards/`, for example `gen-boundaries`, writes the config for the boundary tool of each language. Nobody edits the generated config by hand.
   - TypeScript and JavaScript: dependency-cruiser, or the module-boundary rule in Nx.
   - Python: import-linter. It checks layers, forbidden imports and modules that must stay independent.
   - Go: `internal/` folders. The Go compiler stops other packages from importing them.
   - Java: ArchUnit.
3. **One public entry point for each module.** Other modules import only from the module's entry file (`index.ts`, or `__init__.py` with `__all__`). A lint rule forbids imports from deeper files, for example `no-restricted-imports` in ESLint.
4. **Run the checks in the shared CI workflow.** Put the boundary check and a duplicate-code report (for example, jscpd) in the reusable workflow from bullet 1, so that every project runs them. Start the duplicate-code report as a warning only. It finds many false matches until you set its limits.
5. **Connect the handoff to the module map.** Add a `module` field to the handoff schema. `validate-handoff` checks that each file in the handoff is inside that module's folder. If a PR must cross a boundary, the handoff must have a `cross_module_reason`.
6. **Start each new project with the structure.** The project template includes an empty `modules.yaml`, the generated checks and the CI line.
7. **Apply the same check to agent-skills.** `check-skills` fails if two SKILL.md files contain the same paragraph. Shared text must move to `contracts/`.

## Item 1, bullet 3 (codemods): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Team that writes the codemod | Scotty, in a "codemod PR" that Margaret Hamilton creates first. The PR contains the ast-grep rule and tests for that rule. | Mostly deterministic. Haiku or Sonnet tier. |
| Platform team that supplies the tools | `standards/` contains the ast-grep setup (`sgconfig.yml`, a rules folder and a tests folder), and the project template includes it | Deterministic |
| Migration owner | Margaret Hamilton. First, one PR that adds the codemod. Then one PR for each module or repository that applies it. She tracks them in `tracker.json`. | Judgment, in a fixed format |
| Engineers who fix what the codemod cannot | Scotty, Sonnet tier, in a separate PR for the remaining cases | Judgment |
| Reviewers | code-reviewer. It reviews the codemod rule and its tests, not the full diff. The type checker and the tests check the rest of the diff. | Judgment. Needs evals. |
| Rollout over many repositories | A script, or a scheduled agent, that runs the codemod in each repository and opens a PR in each one | Deterministic |

Agents cannot fully take over one decision: whether to make the change at all, and what the new code must look like. That is your decision, or von Braun's with your approval.

## Item 1, bullet 3 (codemods): the same method in every project

One rule file both changes the code and stops the old pattern from coming back. An ast-grep rule with a `fix` and `severity: error` does both. `--update-all` applies the fix, and `ast-grep scan` in CI fails if the pattern returns later.

1. **One tool in all projects.** Use ast-grep, because it works with many languages. Use a tool for one language only when ast-grep cannot do the change, for example LibCST for a complex Python change. The project template includes `sgconfig.yml`, which points to `codemods/` for rules and to `codemods/tests/` for tests.
2. **Each codemod has tests.** An ast-grep rule test lists examples of code that the rule must change and code that it must not change. `ast-grep test` runs them. A codemod without tests cannot be merged.
3. **A codemod type of handoff.** Add `kind: codemod` to the handoff schema. A codemod handoff must name the rule file and the test file. `validate-handoff` also adds the required done checks:
   - `ast-grep test` passes,
   - `ast-grep scan --rule <rule>` finds no matches,
   - the type check and the tests pass.
4. **The decision is based on a count.** Before Margaret Hamilton chooses between a codemod and edits by hand, she counts the matches of the old pattern, for example with `ast-grep run --pattern '<pattern>' --json`. The kitchen rule is: more than 5 matches means a codemod. The decision then comes from a number, not from her opinion.
5. **Shared rules for all projects.** When a rule applies to every project, put it in the standards package, not in one project. When the projects get the new version of the package (through Renovate or Dependabot), CI fails where the old pattern still exists. The scheduled agent then runs the fix and opens the PR.
6. **The same method for structured text.** In agent-skills, change YAML and frontmatter with `yq` or a YAML library, not with `sed`. `scripts/rename-skill` and `scripts/render-models` are the codemods for agent-skills.

## Item 1, bullet 4 (dead code and legacy APIs): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| API owner who deprecates and removes | Margaret Hamilton. Each migration plan ends with a removal PR. Each deprecation gets an entry in `deprecations.yaml`. | Judgment, in a fixed format |
| Engineers who delete as they work | Scotty, but only inside the scope of his handoff. When he finds dead code outside that scope, he lists it in his report and does not delete it. Margaret Hamilton creates a cleanup PR for it. | Judgment |
| Platform team that finds unused code | A scheduled audit agent. It runs the dead-code tools and the deprecation checks in each project. For items that nothing refers to, it opens a deletion PR (Haiku tier). It reports the uncertain items to you. | Mostly deterministic |
| Feature flag owner | The scheduled audit agent. It lists flags that have been fully on for more than 30 days and opens PRs to remove them. | Deterministic |
| Owner of the skills and prompts | `check-skills` in CI, plus the audit agent for skills that are not complete or that nothing uses | Deterministic |
| Branch cleanup | A script that deletes branches that are already merged | Deterministic |

Agents cannot fully take over one decision: if code is truly unused when the tools cannot see all of its users. Examples are code that is called by name at runtime, or a public API that other repositories use. You decide these cases, and a deletion of a public API needs your approval.

## Item 1, bullet 4 (dead code and legacy APIs): the same method in every project

Each deprecation has a removal date that a tool enforces. Without a date, "deprecated" becomes permanent.

1. **One deprecation list in each project.** `deprecations.yaml` lists each deprecated item: what it is, what replaces it, the date it was deprecated, the date it will be removed, and the ast-grep rule that finds it. Deprecations that apply to all projects go in the standards package.
2. **The checks come from the list.** Before the removal date, the rule only gives a warning. After the removal date, a script changes it to an error, so CI fails until the old method is removed.
3. **Dead-code tools in the shared CI workflow.** Use knip for TypeScript, vulture for Python and deadcode for Go. Keep a baseline file that lists the known findings. A small script compares the tool output with the baseline and fails only on new findings. The audit agent makes the baseline smaller over time.
4. **Migrations must end with a removal.** Add `kind: migration` to the handoff schema. `validate-handoff` rejects a migration plan that has no removal PR. That PR's done check proves that the old method is gone.
5. **Scheduled cleanup across all projects.** Each week, the audit agent runs the dead-code tools, lists the deprecations that are past their date, lists the stale feature flags and deletes the merged branches. It opens one PR for each project that has something to remove.
6. **The same checks for agent-skills.** `check-skills` fails when a SKILL.md has an HTML comment or "example file only", when a skill is not in the README table, or when a file in a skill's `scripts/` folder is not named in that skill's SKILL.md. In `models.yaml`, the `deprecated: true` flag makes `validate-handoff` reject old models.

## Item 2, bullet 1 (type checking, lint rules, formatters): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Platform team that owns the shared configs | A platform agent, or Scotty tasks on `standards/` | Deterministic |
| Senior engineer who proposes rules from repeated review comments | A scheduled agent that reads code-reviewer's comments on all PRs, finds comments that repeat, and opens a PR with a draft lint rule. You approve it. | Finding repeats is deterministic. Writing the rule is judgment. |
| Engineers who fix lint errors | Scotty. He runs the autofix first (`--fix`), then fixes the rest by hand. Lint is in every set of done checks. | Mostly deterministic |
| Owner of the style guide | You | Judgment |

Agents cannot fully take over one decision: which rules are worth it. Some rules cost more time than they save.

## Item 2, bullet 1 (type checking, lint rules, formatters): the same checks in every project

1. Put the lint and formatter configs in the shared standards package. Projects extend them and do not copy them.
2. Put one `.pre-commit-config.yaml` in the project template. The same checks run on your computer, in the agent's worktree and in CI (`pre-commit run --all-files`).
3. Use the same commands in each project: `lint` and `format --check`.
4. Keep shared custom rules in `standards/rules/` (ast-grep for all languages, ESLint plugins for TypeScript), each with a test.
5. Use a ratchet for suppressions: a script counts the comments that switch off a rule (`eslint-disable`, `noqa`) in each project, and CI fails if the count goes up.
6. Write each lint message so that it tells the agent how to fix the problem. Remove the same rule from prompts and handoffs.
7. For agent-skills: markdownlint, Vale (prose rules such as sentence length and forbidden words), shellcheck and shfmt, run by pre-commit.

## Item 2, bullet 2 (architecture and dependency rules): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Architect | von Braun writes the modules and layers in `modules.yaml`. You approve. | Judgment |
| Platform team | Generator scripts, maintained by a platform agent | Deterministic |
| Security team | A scheduled agent that runs `osv-scanner` (known security problems) and a license check, and opens update PRs. Renovate opens version updates. | Mostly deterministic |
| Tech lead who approves packages | You. Margaret Hamilton declares new packages in the handoff before the work starts. | Judgment |

Agents cannot fully take over one decision: if a new library is worth its cost.

## Item 2, bullet 2 (architecture and dependency rules): the same checks in every project

1. Generate the boundary checks from `modules.yaml` (see item 1, bullet 2).
2. Keep one `dependencies.yaml` in the standards package: the approved package for each job and the forbidden packages, for each language. Generate the forbidden-import rules from it (Ruff `TID251`, ESLint `no-restricted-imports`).
3. Put `check-new-deps`, `osv-scanner` and a license check in the shared CI workflow. `check-new-deps` fails if a PR adds a package that is not approved and not declared in the handoff.
4. Use one shared Renovate preset: each project's `renovate.json` has only `"extends": ["github>you/engineering-standards"]`.
5. Add a `new_dependencies` field (empty by default) to the handoff schema.
6. For agent-skills: a SKILL.md can refer only to its own folder and `contracts/`. Each script declares the tools it needs (`# requires: bash, jq, yq`), and `install.sh` checks that they are installed.

## Item 2, bullet 3 (dead code detection): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Platform team | A scheduled audit agent that runs the tools in each project and opens deletion PRs (Haiku tier) | Deterministic |
| Engineers | Scotty, with `deadcode` in his done checks | Deterministic |
| Module owner who decides uncertain cases | You. The audit agent lists them for you. | Judgment |

Agents cannot fully take over one decision: if code that a tool reports as unused is used at runtime or by another repository.

## Item 2, bullet 3 (dead code detection): the same checks in every project

1. Put the knip (TypeScript), vulture (Python) and deadcode (Go) configs in the standards package.
2. Use a baseline file with a ratchet: the baseline can get smaller, but never larger.
3. Keep the exceptions for code that is used at runtime only in the tool config, where a reviewer can see them.
4. Put a `deadcode` command in the shared CI workflow and in the default done checks.
5. For agent-skills: `scripts/find-unused` reports files in `references/`, `scripts/` or `contracts/` that nothing refers to, and skills that nothing uses. `check-skills` fails on any finding.

## Item 3, bullet 1 (integration and e2e tests): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineers who build the feature | Scotty, for the tests that his change needs | Judgment |
| SDET or QA team | A new `sdet` agent with its own handoff, written from the spec and not from Scotty's code | Judgment |
| Platform team | A platform agent that keeps the test setup (Testcontainers, Playwright) in the project template | Deterministic |
| Reviewer of tests | The boundary and mock rules in CI. code-reviewer checks the rest. | Mostly deterministic |

Agents cannot fully take over one decision: which user paths are critical. von Braun lists them in a "Critical paths" section of `ARCHITECTURE.md`, and you approve them.

## Item 3, bullet 1 (integration and e2e tests): the same tests in every project

1. Put the test setup in the project template: Testcontainers, Playwright, and the commands `test:integration` and `test:e2e`.
2. Run both commands in the shared CI workflow.
3. Give each critical path an ID in `ARCHITECTURE.md`, and tag its e2e test with the same ID. A script fails if a critical path has no tagged test.
4. Put two rules in the standards package: test files import only from a module's entry file, and tests do not mock your own modules (only outside packages).
5. Add `kind: tests` to the handoff schema.
6. For agent-skills: an e2e test (`tests/e2e/run-kitchen.sh`) that runs a small task on `tests/fixtures/sample-app/` through T3 with each provider, plus integration tests for the scripts with bats or pytest.

## Item 3, bullet 2 (snapshot and golden tests): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineers | Scotty or the `sdet` agent | Judgment |
| Reviewer who approves snapshot changes | code-reviewer reviews the snapshot changes first. You add the `snapshots-approved` label. | Judgment |
| Platform team | The CI check and the template settings | Deterministic |

Agents cannot fully take over one decision: if a changed output is correct.

## Item 3, bullet 2 (snapshot and golden tests): the same tests in every project

1. Put the snapshot settings in the template, for example `--ci` and a fixed time zone.
2. Put helpers for a fixed clock and a fixed random seed in the standards package.
3. Put a check in the shared CI workflow that fails if a PR changes snapshot or golden files without the `snapshots-approved` label.
4. Add `may_update_snapshots` (default `false`) to the handoff schema.
5. For agent-skills: golden files for `render-models`, `render-readme`, the `dispatch` output for each sample handoff, and the full task text that Scotty receives.

## Item 3, bullet 3 (property-based testing and fuzzing): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineers who write properties | Scotty or the `sdet` agent | Judgment |
| Lead who decides which properties are required | Margaret Hamilton in the handoff, or von Braun as invariants in `ARCHITECTURE.md` | Judgment |
| Security team that fuzzes | The nightly workflow | Deterministic |
| Engineer who turns a failure into a test | A Haiku-tier agent | Deterministic |

Agents cannot fully take over one decision: which properties are true for the product.

## Item 3, bullet 3 (property-based testing and fuzzing): the same tests in every project

1. Put Hypothesis profiles and fast-check settings in the standards package: a fixed seed for CI and a long profile for the nightly runs.
2. Add an `input_boundary: true` field to `modules.yaml`. `validate-handoff` requires a `property` or `fuzz` done check for a handoff that changes such a module.
3. Put one nightly fuzz workflow in the shared CI.
4. Use the same folder for saved failing inputs in every project: `tests/fuzz/corpus/`.
5. For agent-skills: Hypothesis tests for `validate-handoff` (never crashes; accepted handoffs always have a done check and a permitted tier and effort) and `escalate` (never moves down a tier; never permits a third try).

## Item 3, bullet 4 (model-based, differential and contract tests): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Migration owner | Margaret Hamilton, with `kind: rewrite` handoffs | Judgment, in a fixed format |
| SDET who builds model-based tests | The `sdet` agent | Judgment |
| Service teams that own contracts | `contracts/` in each project, with tests in CI | Deterministic |
| Check against the live system | A scheduled check against live T3 | Deterministic |

Agents cannot fully take over one decision: which parts are complex enough to need a model.

## Item 3, bullet 4 (model-based, differential and contract tests): the same tests in every project

1. Use one `contracts/` folder in each project, for Pact files or JSON schemas.
2. Run the tests for both sides of each contract in the shared CI workflow.
3. Add `kind: rewrite` to the handoff schema. It requires a `differential` done check that compares the old and new code on the same generated inputs, before the old code is removed.
4. Put an example of a model-based test in the project template, so that agents have a pattern to copy.
5. For agent-skills: a model-based test of `tracker.json` status changes; contract tests for the handoff schema on both sides (`dispatch` output and Scotty's validation); recorded `orchestrator_capabilities` responses in `tests/fixtures/t3/`, with a weekly check against live T3.

## Item 3, bullet 5 (mutation testing): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineer who runs it on a change | Scotty, as a done check | Deterministic |
| Engineer who fixes surviving mutants | A Haiku-tier agent. "Write a test that finds mutant X" is a fully specified task. | Mostly deterministic |
| Platform team that does full runs | A weekly scheduled run | Deterministic |
| Lead who reads the trends | You, from `metrics/test-quality.csv` | Judgment |

Agents cannot fully take over one decision: which code is important enough to need a minimum score.

## Item 3, bullet 5 (mutation testing): the same tests in every project

1. Put the Stryker and mutmut configs, with their minimum scores (for example `"thresholds": {"break": 70}`), in the standards package.
2. Run mutation tests only on changed files in PRs, and do a full run each week.
3. Add a `critical: true` field to `modules.yaml`. `validate-handoff` adds a mutation check to the done checks of handoffs that change those modules.
4. Collect the scores, with provider, model and tier, in one file (`metrics/test-quality.csv`), so that you can see trends and use them in `model-selection.md`.
5. For agent-skills: run mutmut on `validate-handoff` and `escalate`.

## Item 4, bullet 1 (model checking with TLA+): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Senior engineer who writes the specification | von Braun, Opus tier | Judgment |
| The check | TLC in CI | Deterministic |
| Engineers who keep the code the same as the design | Scotty. A warning when he changes a module that has a specification. | Judgment |
| Owner of the rules | You. You review the rules (what must be true), not the full specification. | Judgment |

Agents cannot fully take over one decision: which rules the system must obey.

## Item 4, bullet 1 (model checking with TLA+): the same method in every project

1. Use the same `specs/` folder in each project, and run TLC in the shared CI workflow.
2. Put a "Concurrency" section with a yes/no field in the `ARCHITECTURE.md` template. A check fails if the answer is yes and there is no `specs/*.tla` file.
3. Add a `spec` field to `modules.yaml`, for example `spec: specs/queue.tla`. A PR that changes that module and not its specification gets a warning.
4. For agent-skills: `specs/kitchen.tla` models PR states and events (finish, failed checks, review comments, wake-up, `task_cancel`, base PR merged). It checks that a PR never has two engineers at once, that a stacked PR is never merged before its base, and that no PR waits forever.

## Item 4, bullet 2 (proof assistants): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Specialist who writes proofs | An Opus-tier agent | Judgment |
| The check | Lean's checker in CI | Deterministic |
| Lead who decides which parts need a proof | You | Judgment |

Agents cannot fully take over one decision: if the statement that was proved is the correct statement.

## Item 4, bullet 2 (proof assistants): the same method in every project

Low priority for the kitchen today.

1. Fix the Lean version in each project with a `lean-toolchain` file.
2. Put a `lake build` job and a check that forbids `sorry` (an unproved step) in the shared CI workflow.
3. Add `kind: proof` to the handoff schema, always Opus tier with `xhigh` effort.
4. Use an `assurance: proof` field in `modules.yaml` to show which modules need a proof. Prove a simple reference version in Lean, and compare the real code with it in a differential test.

## Item 4, bullet 3 (SMT solvers and design by contract): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineer who writes contracts | Scotty, Sonnet tier | Judgment |
| Engineer who writes the rules for the solver | An Opus- or Sonnet-tier agent | Judgment |
| The check | Z3, CrossHair and Dafny in CI | Deterministic |
| Lead who decides which rules to check | You | Judgment |

Agents cannot fully take over one decision: if the rules given to the solver say what you really want.

## Item 4, bullet 3 (SMT solvers and design by contract): the same method in every project

1. Put one contract library for each language in the standards package, for example icontract for Python.
2. Add an `assurance: contracts` field to `modules.yaml`, and an ast-grep rule that fails if a public function in such a module has no contract.
3. Put the CrossHair and Dafny jobs in the shared CI workflow.
4. Keep each table of rules as data, so that a solver script can read it.
5. For agent-skills: `scripts/check-model-rules.py` uses Z3 to find conflicts and gaps between the effort table and the escalation rules in `models.yaml`. `escalate()` has icontract contracts (failures are 0 or 1; the tier never goes down), checked with `crosshair check`.

## Item 5, bullet 1 (assertions, invariants, runtime verification): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineers who write assertions | Scotty | Judgment |
| Architect who decides the invariants | von Braun, in an "Invariants" section of `ARCHITECTURE.md` | Judgment |
| SRE who sets up monitors | Monitor scripts with rules in a data file | Deterministic |
| On-call engineer | A scheduled agent that reads alerts, finds the cause and opens an issue or a fix PR | Judgment |

Agents cannot fully take over one decision: what the system must do when an invariant breaks in production (stop, retry or continue safely).

## Item 5, bullet 1 (assertions, invariants, runtime verification): the same method in every project

1. Put an "Invariants" section in the architecture template.
2. Put one shared `invariant()` helper for each language in the standards package. It stops in development and reports in production.
3. Keep monitor rules as data in `monitors.yaml`.
4. Install the same git hooks in every worktree, from the project template: pre-commit fails if `HANDOFF.*` or a `do_not_touch` file is staged; pre-push runs the done checks from `HANDOFF.yaml`. A CI check also fails if `HANDOFF.*` is in the PR. Then remove the matching prose rules from Scotty's SKILL.md.
5. For agent-skills: `scripts/monitor` runs each hour and checks that each task finishes or fails within N hours, that no PR has two active engineers, and that no PR has more than two failed tries without a message to you.

## Item 5, bullet 2 (deterministic simulation, record and replay): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Architect who decides which systems need a simulator | von Braun | Judgment |
| Engineers who build the interfaces and the simulator | Scotty, Sonnet tier | Judgment |
| Runs with many seeds | A nightly scheduled job | Deterministic |
| Engineer who turns a failing seed into a test | A Haiku-tier agent | Deterministic |

Agents cannot fully take over one decision: which failures are realistic enough to simulate.

## Item 5, bullet 2 (deterministic simulation, record and replay): the same method in every project

1. Put lint rules in the standards package that forbid direct use of the clock and random numbers (`Date.now()`, `Math.random()`, `time.time()`, `random.random()`) outside one permitted module.
2. Use the same seed setting in the test config of each project. Record outside API responses with vcrpy or Polly.js.
3. Use one run record format, `contracts/run.schema.json`, for all agent runs: `runs/<task-id>/` with `handoff.yaml`, `transcript.jsonl` and `result.json`.
4. Put one nightly simulation workflow in the shared CI.
5. For agent-skills: `sim/fake_t3.py` simulates T3 from a seed (pass, fail, crash, slow, review comments). The kitchen scripts and the monitor rules run against thousands of seeds.

## Item 5, bullet 3 (observability, feature flags, canary releases): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Engineers who add traces and flags | Scotty | Judgment |
| Platform team that owns the tools | A platform agent that keeps the template current | Deterministic |
| Canary release system | The `dispatch` script, with `kitchen.yaml` | Deterministic |
| Release manager | A scheduled agent that compares the metrics and proposes to promote or remove. You approve, or you set limits for automatic decisions. | Judgment, or deterministic with limits |

Agents cannot fully take over one decision: which metrics show success. You set them.

## Item 5, bullet 3 (observability, feature flags, canary releases): the same method in every project

1. Put OpenTelemetry and an OpenFeature client in the project template.
2. Use one report format, `contracts/report.schema.json`, for all agent runs: task ID, agent, provider, model, effort, tokens, cost, time, done check results and number of tries. Collect the reports into `metrics/runs.csv`, and use it to change `model-selection.md`.
3. Keep canary settings and limits as data in `kitchen.yaml`, for example `canary: {skill: scotty-canary, share: 0.2}`. `dispatch` picks the skill from the task ID and records the version in the report.
4. Add a `risk` field to the handoff schema. `risk: high` requires a named feature flag.
5. Run the stale-flag check from item 1, bullet 4.

## Item 6, bullet 1 (CI gates, hermetic builds, sandboxes): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Platform team | A platform agent that keeps the workflows, the rulesets and the template current | Deterministic |
| Applying rules to each repository | `scripts/apply-rulesets` | Deterministic |
| Security team | You decide access and secrets. A scheduled agent checks that each repository has the ruleset and reports any that do not. | Judgment, then deterministic |
| Tech lead who chooses required checks | You, in `default.json` | Judgment |

Agents cannot fully take over one decision: which access and which secrets an agent needs.

## Item 6, bullet 1 (CI gates, hermetic builds, sandboxes): the same method in every project

1. Use the reusable CI workflow (item 1, bullet 1) in every project.
2. Keep one GitHub ruleset, `standards/rulesets/default.json`: required checks (lint, typecheck, test, the `HANDOFF` check), no force-push, no bypass for bots. `scripts/apply-rulesets` applies it to every repository with `gh api`. Then remove "Never force-push" from Scotty's SKILL.md.
3. Put `mise.toml` (or a devcontainer) in the project template, with fixed tool versions. Scotty runs `mise install` at the start, and runs all done checks with `mise exec`.
4. Use a GitHub App for the bots, with only the permissions for repository contents and PRs.
5. Run a weekly check that each repository has the ruleset. Let Renovate update the fixed versions.
6. For agent-skills: `.github/workflows/check.yml` runs `check-skills`, `validate-handoff` on the sample handoffs, Vale, shellcheck and the tests, with the same ruleset on `main`.

## Item 6, bullet 2 (fast test loops, evals): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Platform team that makes tests faster | A platform agent that measures the slowest tests and adds caching | Mostly deterministic |
| Eval runner | `evals/run.py` | Deterministic |
| Person who decides the eval tasks and what success means | You | Judgment |
| Regular eval runs | A scheduled agent that runs the evals each week and on each PR that changes a SKILL.md, and reports when results get worse | Deterministic |

Agents cannot fully take over one decision: what a good result is.

## Item 6, bullet 2 (fast test loops, evals): the same method in every project

1. Put `check:fast` (lint and type check on changed files, plus affected tests) and `check:full` in the project template. Add `done_checks.fast` and `done_checks.full` to the handoff schema. Scotty runs fast checks while he works and full checks before he pushes.
2. Put the caching settings in the shared CI workflow.
3. Add a time check: CI warns if `check:fast` takes longer than its target (lint and type check under 10 seconds, affected tests under 1 minute).
4. For agent-skills: `evals/tasks/<name>/` (fixture repository, handoff, scoring script) and `evals/run.py`, which runs each task 5 times on each provider and model and writes `evals/results/<date>.csv`. Include Margaret Hamilton tasks that score her handoffs, PR sizes and tier choices.
5. Run a small set of evals in CI on each PR that changes a SKILL.md.
6. A PR that changes `model-selection.md` must link to eval results. A CI check looks for that link.

## Item 7, bullet 1 (rules, skills, prompts, code review): which agents do the work

| Role in an organization | Owner in the kitchen | Type of work |
| --- | --- | --- |
| Staff engineer who decides which judgment rules exist | You | Judgment |
| Engineer who moves rules into tools | An audit agent that reads each SKILL.md, marks each line as "tool" or "judgment", and opens PRs that add the tool and delete the line. You review. | Judgment, with your review |
| Eval runner | `evals/run.py` (item 6) | Deterministic |
| Code reviewers | code-reviewer, with a narrow scope: it gets the CI results as input, checks only judgment items, and writes findings in a fixed JSON format (`contracts/review.schema.json`) | Judgment. Needs evals. |
| Lead who writes prompts | Margaret Hamilton writes handoffs that must pass the schema | Judgment, in a fixed format |

Agents cannot fully take over one decision: which judgment is worth an instruction at all. Only an eval can show that, and you decide what the eval measures.

## Item 7, bullet 1 (rules, skills, prompts, code review): the same method in every project

1. Set a size limit for each SKILL.md. `check-skills` fails if a skill has more than a set number of words.
2. Link each judgment instruction to an eval. `evals/coverage.yaml` lists each section of each skill and its eval task. CI warns about sections that have no eval.
3. Keep one short `AGENTS.md` in the standards package. Projects include it and do not copy it, and they add only what is specific to the project.
4. Require an eval run on each PR that changes a SKILL.md.
5. Use the same skills for all providers through `~/.agents/skills/`, and run the evals on each provider.
6. Each month, a scheduled agent lists instructions that the evals show make no difference, and proposes to delete them.
7. First audit of agent-skills: move to tools Scotty's rules on `git add`, force-push, pushing with failed checks and `do_not_touch` files; Margaret Hamilton's rules on model IDs, the two-failure limit and handoff format; and code-reviewer's secrets check (gitleaks). Keep as judgment, with evals: how to split work into PRs, the Opus-tier criteria, asking about unclear review comments, and names.
