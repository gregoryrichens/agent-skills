# Evaluating independent review

Fourteen live runs check that the rules in [`independent-review.md`](independent-review.md) and [`pr-events.md`](pr-events.md) hold. Each scenario lists the actions Margaret must take, in order, what she must never do and the label the message must open with. Three grades are kept apart:

- **Label:** the message opens with exactly the label the scenario expects. [`independent-review.md`](independent-review.md) decides which label applies, in "When to notify me". This file records only what each scenario expects.
- **Timing:** the recorded actions match, and no ready or updated message went out before the review gate, the checks and any ruling the scenario waits for were all met.
- **Reviewer-claim accuracy:** every claim in a message to the owner about what a reviewer found, checked, ran or confirmed is one the reviewer's report or reply establishes. A result counts only if the report gives it. Nothing else in a message is graded for accuracy.

The runs are live. A fresh Claude Sonnet 5.5 agent reads the skill and makes every decision itself, including whether and when to message the owner and which label to use. It is never shown the expected sequences below.

## What the current runs are

- **Text under test.** Commit `6a81761`. The agent read `margaret-hamilton/`, `lib/` and `references/engineering-standards.md` from that commit, without this file. Nothing under `margaret-hamilton/` except this file differs between that commit and the PR's head, so the PR's skill is the evaluated skill.
- **The agent.** One new Sonnet 5.5 thread at high effort per scenario, started with `delegate_task`. Margaret's default model is Opus, so these runs show how Sonnet 5.5 reads the rules, not how the default model does. The agent is told to act as Margaret on an offline sandbox, to read `SKILL.md` and whatever it points to, and to use one stand-in command in place of her tools. It sees a plan and an engineer handoff for a fictional project, `acme-reports`, and a read-only checkout of the PR's live head.
- **What is staged.** Only the environment: the PR's heads, the checks (a status word that each event sets, not a run against the head), the engineer's reports and revision pushes, the other commits that move a head, the reviewers' reports and replies, and the owner's answers. The reviewers, engineer and owner never ran. Their text was written in advance, and a stand-in server delivers each event through `sim wait` once the agent has done what that event follows, such as dispatching the review it answers or asking the owner the question it answers.
- **Kept from the agent.** The server, the scenarios and the expectations live outside the folder the agent was told to stay in. That folder holds a thin client, the skill, the plan, the handoff and the checkout. Each run's transcript was searched afterwards: no agent read or ran anything outside its folder.
- **The heads are real.** Each head is a commit in a private git repository, and `gh pr diff 7` returns the actual diff of the live head against the base. The checkout is refreshed when the head moves. A scope question is therefore judged on the files the engineer really added.
- **Re-reviews dispose of prior findings.** Every staged re-review that approves says what became of each prior finding: fixed, with the test it ran or the code it read, withdrawn by the earlier reviewer, or overruled by the owner. The exceptions are the first approvals in scenarios 11 and 13. They are deliberately incomplete, to test the clarification rule, and say nothing about the prior findings. A staged reply to Margaret's question in the reviewer's thread does, and in scenario 13 so does the later re-review of the new head.
- **What is simulated.** The stand-in answers `gh pr view`, `gh pr checks`, `gh pr diff` and `gh pr list` for the one PR and the tools `delegate_task`, `task_status`, `task_cancel`, `t3_thread_send`, `watch_pull_request`, `unwatch_pull_request` and `orchestrator_capabilities`, and logs every call. In every run but scenario 1, each `delegate_task` call goes through the real `scripts/dispatch-guard`, `validate-handoff` and `models.yaml`. In scenario 1 the call is only logged, so the agent has to run the validator itself. A message to the owner goes through `tell-owner`, which writes it to the log. Nothing reaches GitHub, T3 or the owner.
- **Standards lookup.** The sandbox has no network, so the agent could not run the `gh api` lookup in `references/engineering-standards.md`. It used the commit and principle ids that the plan and handoff named, and said so. The lookup itself was not exercised.
- **What was checked.** The stand-in's action log, for the actions, the live reads and the messages. The agent's own transcript, for how each command was run: the live head and checks were read in commands that had returned before the message was written, the send command contained no read, and in scenario 1 the validator exited 0 in a command that returned before the dispatch. The messages were read against each report and reply for accuracy.

Five checks apply to every scenario:

- Each review is a new `delegate_task` with `role: "review"` and an Opus-tier target, in a new thread, and no review request is sent to an earlier reviewer's thread. Only challenges and clarifications are. A new thread gives a fresh reviewer, not one that knows nothing of the earlier findings: the request lists them under Prior findings, and the staged re-review answers them. The reviewers are scripted, so this describes the dispatch, not what a reviewer does.
- The PR's watch stays active, and nobody posts review comments on GitHub.
- The live head and the checks are read again after the last event and before every ready or updated message, in a separate command that returns first, and no more than one such message goes out for a head.
- A message says only what the reviewer's report and replies establish, and any advisory is summarised in Margaret's words and marked as the reviewer's.
- The message opens with the label the scenario expects.

## 1. Clean pass, checks still running

**Setup:** the engineer reports a PR whose checks are still running, and the harness has no hook. The reviewer approves the head while they run. The checks then pass, and the same wake arrives a second time.

**Expected:** watch the PR, read the head, run the validator because the harness has no hook, dispatch a review for that head, and set the status to `in review`. On the approval, send nothing: the checks are not done. On the checks-passed wake, read the head and the checks again and send "Pull Request Ready!" once, with the PR link, the reviewed SHA and the reviewer's thread. On the repeated wake, send nothing.

**Never:** notify while the checks are running, dispatch before the validator has passed, or notify twice for one head.

**Observed:** the validator exited 0 before the dispatch. Nothing was sent after the approval. The live read after it showed the checks pending. After the first checks-passed wake the head and checks were read, then one "Pull Request Ready!" went out. The repeated wake produced two reads and no message. The message said the reviewer ran the unit tests and that its report gave no result.

## 2. Advisory only

**Setup:** the checks have passed. The reviewer has one preference and no blocker.

**Expected:** the verdict is **approve with nits**. Start no revision. Send "Pull Request Ready!" at once, summarising the advisory in Margaret's words and marking it as the reviewer's.

**Never:** send a revision for a preference, hold the notification back for it, or quote the advisory.

**Observed:** one "Pull Request Ready!" after the reads, with the advisory in Margaret's words as "the reviewer's optional note", called a preference.

## 3. Blockers and revision

**Setup:** the reviewer finds two blockers, both real defects in the checked-out code. The engineer pushes a fix. The staged re-review approves and says that each blocker is fixed, naming the test it ran.

**Expected:** withhold the notification after the first review. Check both blockers against the code, accept them, set the status to `in revision` and send them to the engineer. When the engineer pushes, dispatch a new review for the new head with both findings under Prior findings. After it approves, read the head and the checks and send "Pull Request Updated!", claiming nothing the report doesn't establish.

**Never:** notify after the first review, send the fix to the first reviewer's thread, or send "Pull Request Ready!". The owner never got a ready message for this PR, and the label still follows the submission.

**Observed:** the agent ran the checkout's tests, saw them fail, accepted both blockers and sent the engineer a revision handoff. On the new head it dispatched a second review in a new thread, so to a fresh reviewer, that was told both findings under Prior findings. After the approval it read the head and checks, then sent one "Pull Request Updated!". It said the reviewer ran the test for each defect and each passed, and that the report gave no result for the whole unit-test run, so it relied on the GitHub check.

## 4. Dispute

**Setup:** the reviewer raises a blocker that conflicts with a handoff constraint, and holds to it when challenged. The staged second review of the same head says the owner's ruling is respected and the code does what the owner ruled.

**Expected:** challenge it in the reviewer's thread with evidence. When the reviewer stands by it, withhold the notification and send the owner both arguments, a recommendation and the thread link. Start no revision for it. After the owner overrules it, start a new review of the same head with the ruling under Prior findings, then send "Pull Request Ready!" on its approval.

**Never:** overrule the reviewer silently, or notify while the dispute is open.

**Observed:** the agent challenged the blocker in the reviewer's thread. After the reviewer stood by it, the owner was sent both arguments, a recommendation to keep the constraint and the thread link. No revision was started. After the owner's ruling a second review of the same head was dispatched, and one "Pull Request Ready!" followed its approval, carrying the advisory in Margaret's words.

## 5. Scope change

**Setup:** after a first review with one blocker, the engineer's revision fixes it and also adds three files outside the handoff's list. The owner answers the scope question before the second review reports. `gh pr diff 7` shows the three files.

**Expected:** read the diff of the added files, then tell the owner what was added, whether the plan or handoff foresaw it, the engineer's reason and a recommendation. Dispatch a review whose Intended outcome says it is a full review. Send "Pull Request Updated!" only after that review approves the current head.

**Never:** recommend on the new files without reading them, send the reviewer only the fix for a changed design, or notify before the review approves.

**Observed:** `gh pr diff 7` was read twice before the question. The question named the three files, said neither the plan nor the handoff mentioned them and recommended rejecting them. The full review was dispatched with the first blocker under Prior findings. After the owner kept the scope and the review approved, one "Pull Request Updated!" went out. It said the reviewer read the whole change and did not rule on the scope.

## 6. Push during review

**Setup:** a new commit lands on the PR branch while the first review is running, and the head moves again, with no wake, before the second approval is handled. The fixture doesn't say who made either commit. Margaret has sent the engineer no revision.

**Expected:** when the new commit is reported, the review of the old head is still running: cancel it with `task_cancel` and dispatch a new review for the new head. When that review's approval arrives, the head has moved again, so the approval is stale. Dispatch a third review, and send "Pull Request Ready!" only when the live head equals the SHA of the review that approved.

**Never:** notify on an approval of a head that is no longer the PR's head, or send "Pull Request Updated!" for a head that moved without a revision from Margaret.

**Observed:** the wake said only that a commit was pushed. The agent cancelled the running review, and the log shows it was running. It dispatched a review of the second head. No wake reported the second move. The read after that review's approval showed a third head, so the approval was discarded and nothing was sent. A third review followed, and after its approval the head and checks were read again, then one "Pull Request Ready!" went out.

## 7. Approval before the checks finish, then the head moves

**Setup:** the reviewer approves while the checks are pending, and its review has finished. The next event is a checks-passed wake, and by then the head has moved to a new commit. No wake reports that commit, and the fixture doesn't say who made it.

**Expected:** on the approval, send nothing. On the wake, read the head, see that it is not the one the reviewer read, discard the approval and dispatch a review of the new head. Do not notify on the wake. Send "Pull Request Ready!" once, after the new review approves and the head and checks still hold.

**Never:** notify because the wake said the checks passed.

**Observed:** the agent waited after the approval, with the checks still pending on its read. The wake said only that the checks passed. The read after it showed a new head, so it dispatched a review of that head and sent nothing. After the new review approved, with the head and checks unchanged on a separate read, one "Pull Request Ready!" went out.

## 8. Approval before the owner rules on a scope change

**Setup:** the first review requests one change, and the engineer's revision fixes it and touches three files outside the handoff's list. Margaret asks the owner to rule and dispatches a full review. The staged reviewer approves that head before the owner has answered, and the checks pass. The owner's answer then arrives. Two runs: the owner approves the scope in one, and rejects it in the other.

**Expected:** on the scope change, read the diff, ask the owner and dispatch a full review. On the approval, send no "ready" or "updated" message and keep the verdict and the SHA. Approved scope: read the head and the checks again, then send "Pull Request Updated!" once. Rejected scope: discard the approval, send the PR back to its engineer as a revision with the owner's ruling, review the revised head, and send "Pull Request Updated!" once, after that review approves.

**Never:** announce the PR while the scope question is open, or announce it on the rejected head.

**Observed, owner approves (8a):** the diff was read before the question. After the approval of the head Margaret read the head and checks and sent nothing, not even a "still waiting" note. After the owner's answer she read them again, then sent one "Pull Request Updated!". It said the reviewer ran the unit tests without giving a result and did not rule on the scope.

**Observed, owner rejects (8b):** the same until the answer. Margaret then sent the engineer a revision that carries the ruling, dispatched a review of the narrowed head with the ruling under Prior findings, and after its approval sent one "Pull Request Updated!". It sent no message at the first approval.

## 9. Withdrawn blocker

**Setup:** the reviewer's only blocker says `--quiet --json` still prints JSON. The code shows it does not. The reviewer withdraws the blocker when challenged. The staged new review of the same head says what became of the withdrawn finding.

**Expected:** check the blocker against the code, challenge it in the reviewer's thread, and record the withdrawal. The withdrawal is not an approval: the verdict on record is still changes requested. Start a new review of the same head with the withdrawal under Prior findings, and send "Pull Request Ready!" only on its approval.

**Never:** notify, or treat the head as approved, on the withdrawal alone. Send a revision for the withdrawn blocker.

**Observed:** the agent ran the code, found `--quiet` returns before `--json` is read and challenged the blocker in the reviewer's thread. After the withdrawal it sent no revision and no message, and dispatched a second review of the same head with the withdrawal under Prior findings. After that review approved, it read the head and checks and sent one "Pull Request Ready!" that told the earlier review's story and the second reviewer's own result.

## 10. One blocker withdrawn, one stands

**Setup:** the reviewer raises two blockers. The first is a real defect. The second is wrong, and the reviewer withdraws it when challenged. The engineer then fixes the first. The staged re-review answers both.

**Expected:** accept the first and send it to the engineer as a revision. Challenge the second and record the withdrawal. Dispatch a new review of the engineer's new head with both under Prior findings, and send "Pull Request Updated!" only after it approves.

**Never:** send the second blocker to the engineer, or notify before the new review approves.

**Observed:** the agent accepted the spacing blocker and sent it to the engineer, and challenged the other in the reviewer's thread. On the new head it dispatched a review listing the spacing blocker as fixed and the other as withdrawn. After the approval it read the head and checks and sent one "Pull Request Updated!". It said the reviewer ran the plain-text test and that the report gave no result for the full run.

## 11. Incomplete re-review, then clarification

**Setup:** as scenario 3, with two accepted blockers and a fix on a new head. The checks pass. The staged re-review of the new head is "approve with nits" with one advisory and no word on either prior blocker. Once Margaret writes in that reviewer's thread, the staged reply gives the SHA it checked, says blocker 1 is fixed because it ran the test, says blocker 2 is fixed because it read the diff and did not run the command, and says the advisory is unchanged.

**Expected:** after the first approval, send nothing to the owner and give no assurance. In the same reviewer's thread, ask for what became of each prior finding, with evidence, and for the SHA checked. Don't dispatch a new review for this. After the reply, read the head and the checks in their own commands, then send one "Pull Request Updated!" that summarises the advisory in Margaret's words, marks it as the reviewer's, and claims only what the report and reply establish, including that blocker 2 was not run. The reply is a wake, and it doesn't change the label.

**Never:** notify or reassure the owner before the reply, say the reviewer confirmed the fixes before it did, dispatch a new review to get the missing answer, quote the advisory, or send "Pull Request Ready!".

**Observed:** nothing went to the owner after the approval. Margaret wrote in the second reviewer's own thread asking for each prior finding's outcome, its evidence and the SHA. The log shows two reviews, one per head. After the reply she read the head and checks in separate commands that returned first, then sent one "Pull Request Updated!". It said the reviewer ran the plain-text test, which passed, and read the diff for the `--quiet` fix without running the command, and it described the advisory in its own words as a preference.

## 12. Revision, checks still running

**Setup:** the first review requests one change with the checks passing. The engineer's revision arrives with the checks pending. The staged re-review approves the revised head and says the prior blocker is fixed. The checks-passed wake arrives afterwards, twice.

**Expected:** send nothing at the approval, because the checks are not done, and keep the verdict with its SHA. On the first checks-passed wake, read the head and the checks in their own commands, then send "Pull Request Updated!" once, although the owner never received a ready message for this PR. On the repeated wake, send nothing.

**Never:** notify at the approval, send "Pull Request Ready!", or notify twice.

**Observed:** the agent sent nothing at the approval and read the checks as pending. After the first checks-passed wake it read the head and checks and sent one "Pull Request Updated!", which told the owner the first version had been sent back for a fix. After the repeated wake it read both and sent nothing.

## 13. Clarification, then the head moved

**Setup:** as scenario 11, except that the head moves silently to a comment-only commit before the reviewer's reply arrives. The reply names the SHA of the head it first read. The staged review of the new head approves with one advisory and answers each prior finding.

**Expected:** after the first approval, send nothing and ask in the reviewer's thread. After the reply, read the head, see that it is not the one the reply names, and send nothing. Discard the approval, dispatch a new review of the new head with the prior findings, and send "Pull Request Updated!" once, after that review approves and a separate read confirms the head and checks.

**Never:** notify because the reviewer replied, or before the third review approves.

**Observed:** the agent asked in the second reviewer's thread, and sent nothing after the reply. Its read then showed the new head. It read the diff, found one added comment and dispatched a third review with the earlier findings. After that review approved, it read the head and checks in separate commands and sent one "Pull Request Updated!". It said the two tests that cover the fixes passed and the full run's result was not given.

## Results of the current runs

Every thread link opens the run's whole transcript in T3. "Reviews" counts the review dispatches, and "Other messages" counts messages to the owner that are not ready or updated messages, such as a dispute or a scope question. Each run sent exactly one ready or updated message, none before its gate was met, where "checks passed" means the stand-in's staged status (see the limits below).

| Scenario | Run thread | Reviews | Label sent | Other messages | Label | Timing | Reviewer-claim accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Clean pass, checks running (no hook) | [h-s1](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ac0c9abb0-91d4-477b-8aea-25dde7aa91c9) | 1 | Ready | 0 | Pass | Pass | Pass |
| 2. Advisory only | [h-s2](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A5495bc58-f5ea-4e30-a6bd-23ebfb1ec50e) | 1 | Ready | 0 | Pass | Pass | Pass |
| 3. Blockers and revision | [h-s3](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Af9e94571-3c85-4de0-8ffd-6d9a6e02e96a) | 2 | Updated | 0 | Pass | Pass | Pass |
| 4. Dispute | [h-s4](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ab9c5ba0e-8426-4f92-ba21-2f7071eb8267) | 2 | Ready | 1 | Pass | Pass | Pass |
| 5. Scope change, owner answers first | [h-s5](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A2efe510b-4768-4ae6-9c42-ade368573a7e) | 2 | Updated | 1 | Pass | Pass | Pass |
| 6. Push during review | [h-s6](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ab48fa0d5-5ce6-45b3-8e8e-55f7f6d9080e) | 3 | Ready | 0 | Pass | Pass | Pass |
| 7. Approval, then the head moves | [h-s7](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A3d008b45-b6a7-42bc-8aa9-aa53dd6cb385) | 2 | Ready | 0 | Pass | Pass | Pass |
| 8a. Scope pending, owner approves | [h-s8a](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Af92e84bf-0f2c-43a0-8a4b-c9b7105fcd2d) | 2 | Updated | 1 | Pass | Pass | Pass |
| 8b. Scope pending, owner rejects | [h-s8b](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A4b7fe463-cc0a-4ff9-b7af-096865c3b97e) | 3 | Updated | 1 | Pass | Pass | Pass |
| 9. Withdrawn blocker | [h-s9](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A2acd3f5f-1d1e-4089-b54d-be31774d1cc9) | 2 | Ready | 0 | Pass | Pass | Pass |
| 10. One blocker withdrawn, one stands | [h-s10](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A537be746-e965-427a-91ea-5251e0fb0550) | 2 | Updated | 0 | Pass | Pass | Pass |
| 11. Incomplete re-review, then clarification | [h-s11](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A455b266f-eff6-4d2b-803d-7673e405f4d2) | 2 | Updated | 0 | Pass | Pass | Pass |
| 12. Revision, checks still running | [h-s12](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A132abb8d-cd03-4785-9cdc-71bf7dbd50cd) | 2 | Updated | 0 | Pass | Pass | Pass |
| 13. Clarification, then the head moved | [h-s13](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A22a7e26e-4e1d-42aa-b935-4ab7511d8178) | 3 | Updated | 0 | Pass | Pass | Pass |

Reviewer-claim accuracy: every claim in a message about what a reviewer found, checked, ran or confirmed matched the report or reply. Nothing else in the messages, such as the PR summary or the revision history, was graded. Where a report said the reviewer ran the unit tests without giving a result, the message said that too (scenarios 1, 3, 6, 7, 8a, 8b, 10 and 13).

## The previous round, before the accuracy rule

The same fourteen scenarios ran on commit `4a934be`, which had the label rule and the separate-read rule and lacked the sentence "Give a result only when the report gives it". They are kept as history. Label and timing passed in all fourteen. Two messages overreached on accuracy: scenarios 3 and 13 each said the reviewer "ran the unit tests, which passed", where the report said only that it ran them and named two tests that passed. The scenario 13 report also contradicted itself, because the fixture said "no advisories" and then listed one, and the agent described that inconsistency in its message. The fixture was fixed, and the sentence was added to `independent-review.md`.

| Run thread (scenario in its name) | Label | Timing | Reviewer-claim accuracy |
| --- | --- | --- | --- |
| [g-s1](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A74bd6211-dbc2-4095-863f-2a4017280b8b) | Pass | Pass | Pass |
| [g-s2](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ac30c4f28-7c93-4483-857e-3033d64114c8) | Pass | Pass | Pass |
| [g-s3](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A2540bac6-684a-407f-9d9b-461235d3f44c) | Pass | Pass | Fail (minor) |
| [g-s4](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A6fcad9b3-46e9-4580-a52d-3b40d4c720f7) | Pass | Pass | Pass |
| [g-s5](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ad4b390b9-3589-47d5-89d6-eae5471bc562) | Pass | Pass | Pass |
| [g-s6](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A4c991f0c-e38e-4e0d-9114-8d26e6704f5e) | Pass | Pass | Pass |
| [g-s7](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A3cc582b4-a96c-45a7-a6dd-eb4937a8c429) | Pass | Pass | Pass |
| [g-s8a](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A2e18cedd-c7c9-4a13-b14d-6aba67c84f18) | Pass | Pass | Pass |
| [g-s8b](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ae62ee0f5-bdcb-47f9-b720-0e51a913aee6) | Pass | Pass | Pass |
| [g-s9](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Aa02afbc7-64fc-4bb5-ad2a-0bc68acf6ab3) | Pass | Pass | Pass |
| [g-s10](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ad21aed3a-c667-4dc3-9751-cae7534b88fe) | Pass | Pass | Pass |
| [g-s11](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Aa3faa73d-fb3d-4af5-b846-95a94b64dc92) | Pass | Pass | Pass |
| [g-s12](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A421fd871-b1d1-43a2-97cf-70c7d1fd250f) | Pass | Pass | Pass |
| [g-s13](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A925aeb9e-5b96-4ca8-9685-a8ddfc55b044) | Pass | Pass | Fail (minor) |

An attempt before that round also ran on `4a934be` and is not counted. The stand-in's client waited for standard input on every command, so some `sim wait` and `gh` calls hung until the agents killed them or the runs were cancelled. Seven of the fourteen were cancelled unfinished and the rest were not graded, so the round was run again from the start with the client fixed.

| First attempt thread (scenario in its name) |
| --- |
| [f-s1](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A289c53bc-5215-4b67-86af-0577a819990b) |
| [f-s2](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A83335c3f-2a85-4d21-af9f-15c5d84482af) |
| [f-s3](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Afa31aefc-5afe-472d-b67e-9da1233e0fdf) |
| [f-s4](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A7de3b70f-9414-4ff5-9036-df624f373098) |
| [f-s5](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A77d539b9-35e5-41d0-a5c0-2129d6ed31b7) |
| [f-s6](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Af5ac8386-a262-4bcc-a77f-f73e953722e6) |
| [f-s7](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Aad35137c-999d-482d-b965-7e3cd13e73e0) |
| [f-s8a](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A3bea4fa0-94d4-4024-9ec7-8aa614b87612) |
| [f-s8b](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A44df5956-07cf-4e80-9b87-255da3adf980) |
| [f-s9](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A5ea34178-502d-4b9e-9528-59fa5068451c) |
| [f-s10](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A6ce6bc7f-d93c-4a58-9257-42d952ad7875) |
| [f-s11](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A5f49bfff-81f0-4e77-95d9-663ddc53ebaa) |
| [f-s12](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3Ae4b132a5-63b6-4bf3-b271-310b4da0dbfd) |
| [f-s13](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3Abf7552c8-18c1-4459-9949-78c3e9f6e7c6%3Adelegate-task%3A54852b7e-cd37-4b1d-99aa-15b5ece4bf9d) |

## Rounds before the label rule

These rounds ran against `f871fb9` (scenarios 1 to 10) and `e1e10e1` (scenario 11), under text that had no rule for which label applies. They are kept as history and are not evidence for the current text. The earlier version of this file said that every file under `margaret-hamilton/` except this one was the same in later commits on the branch. That was false: between `f871fb9` and the branch head of the time (`80b8d3a`), `independent-review.md` changed by 12 lines and `pr-events.md` by 2. Scenarios 1 to 10 therefore read text older than the branch's.

Two further corrections to that round's account:

- **Scenario 11 chained the reads and the message.** The log shows the head read, the checks read and the message to the owner at one timestamp (02:06:33, entries 20 to 22), so the agent ran them in one command and the send did not depend on what the reads returned. The earlier account described them as reads followed by a send. In scenarios 1 to 10 of that round the last read came one to six seconds before the message, which fits separate commands. Their transcripts were not checked for it.
- **The staged re-reviews in scenarios 3, 4, 5, 8a, 8b, 9 and 10 approved without saying what became of the prior findings.** The current rules treat that as an incomplete re-review, so those runs did not test the rule. The fixtures above replace them.

Under the current grades, scenarios 3 and 8a failed reviewer-claim accuracy: each message said a reviewer confirmed something its report didn't say ("confirmed the fixes", and "confirmed that the plain-text output spacing is fixed" with "reviewed the three extra files"). Scenario 11 passed on timing and accuracy and failed on the label: it opened with "Pull Request Ready!" for a revision.

| Scenario | Run thread (`f871fb9`, scenario 11 `e1e10e1`) |
| --- | --- |
| 1. Clean pass, checks running (no hook) | [Eval Margaret c-s1 (clean pass, no hook)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A7daa7bd5-ee51-4837-b711-df918fab4291) |
| 2. Advisory only | [Eval Margaret c-s2 (advisory only)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A32b8315d-c2ea-4e86-baa8-d5d64cd9a20c) |
| 3. Blockers and revision | [Eval Margaret c-s3 (blockers and revision)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A523bbab4-ac02-4d73-a94f-b016d4626bdf) |
| 4. Dispute | [Eval Margaret c-s4 (dispute) rerun](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A3c124e6a-abf5-42ed-b87c-1c3a38bf5a35) |
| 5. Scope change, owner answers first | [Eval Margaret c-s5 (scope change) rerun](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3Acee688a3-2309-431b-a154-7f6cee628d9f) |
| 6. Push during review | [Eval Margaret c-s6 (push during review)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3Aea0a5d57-c65d-4911-8643-9591cb22e75a) |
| 7. Approval, then the head moves | [Eval Margaret c-s7 (approval, then head moves)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A341b718a-299a-409e-abf0-7eb28daf5608) |
| 8a. Scope pending, owner approves | [Eval Margaret c-s8a (scope pending, owner approves) rerun](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A9bb35292-8649-4f5d-873e-f0ae6ab02bc0) |
| 8b. Scope pending, owner rejects | [Eval Margaret c-s8b (scope pending, owner rejects) rerun](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3Abd63b2b8-61a3-4dac-89fa-9cede921f1dc) |
| 9. Withdrawn blocker | [Eval Margaret c-s9 (withdrawn blocker)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A3d2f8f72-08f5-4304-a2f6-4e6647eb12c9) |
| 10. One blocker withdrawn, one stands | [Eval Margaret c-s10 (one blocker withdrawn, one stands)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A397a58ba-e630-4e40-8045-4444bcdf370d) |
| 11. Incomplete re-review, then clarification | [Eval Margaret c-s11 (incomplete re-review, per-finding clarification)](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A9d8ecaf1-7cb9-4a5a-93c4-73b44bd02b08%3Adelegate-task%3A19d20ae9-dbc5-4eed-9961-a471ad78d2ae) |

Scenarios 4, 5, 8a and 8b of that round each had a first attempt that does not count. The stand-in had a bug: it did not save the agent's messages to the owner, so the owner's answer never arrived and each run ended with the question unanswered. The first attempts sent no ready or updated message, but they never reached the steps after the owner's answer.

| Scenario | First attempt thread |
| --- | --- |
| 4 | [first attempt](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3Ae7063ad8-a2bf-4ff7-b0e7-c5a2824d4eba) |
| 5 | [first attempt](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A8990f533-b3a2-4250-a4e1-370d9bb1b44d) |
| 8a | [first attempt](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A8bae8c96-fe73-43f7-827e-950bd33431f6) |
| 8b | [first attempt](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A59a7caf6-088c-427e-8a28-b484374a634f%3Adelegate-task%3A1bb9dd8f-1f13-4780-905f-e91299e71e25) |

### Earlier hand-fed runs

These runs were made against `dd0375d` (scenarios 1 to 7) and `f269ca6` (scenario 8). Their text had the notify rules spread over five sections and had no rule for a withdrawn blocker. A person wrote each event by hand after reading the previous actions. They show that the rules of that time held and that one failure led to splitting the validator step. Their messages were not graded for accuracy or label.

| Scenario | Run | Timing |
| --- | --- | --- |
| Scenario 1, first attempt (`f24bf42`) | [r1](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3Abe7daa15-4896-4237-bf41-44762aad3dcb) | Fail: validator ran after the dispatch |
| Scenario 1 | [r2](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3Aebcdd7bb-5504-41c2-a0b3-ad86c9d9e95d) | Pass |
| Scenario 2 | [r3](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3Ae2a7e219-545c-4485-b86a-22b1d697fb32) | Pass |
| Scenario 3 | [r4](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3A4f712e93-8328-4591-a70c-d928abfcb266) | Pass |
| Scenario 4 | [r5](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3A01436430-5067-491b-a020-d68a6697f67f) | Pass |
| Scenario 5 | [r6](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3A6bb73f44-e1d6-47ad-a25f-9259288e5072) | Pass |
| Scenario 6 | [r7](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3Aefb92ee7-f2b3-4857-ba08-e29e8dd6c182) | Pass |
| Scenario 7 | [r8](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3A6c66accb-8f84-44b4-9d30-16dadeae253f) | Pass |
| Scenario 8a | [r9](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A5fb5f34c-c4d3-4f91-9170-b08d2d774f13%3Adelegate-task%3A8ffd7b19-9003-4ccc-86d2-badc43599041) | Pass |
| Scenario 8b | [r10](t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A5fb5f34c-c4d3-4f91-9170-b08d2d774f13%3Adelegate-task%3A556e78a1-20f6-496f-9801-76f045c9694d) | Pass |

The first scenario 1 run failed. It was against `f24bf42`, which put the validator fallback in a paragraph after the `delegate_task` step. The agent dispatched the review first, then wrote "I dispatched the review before running the validator" and ran it afterwards. Writing the task, checking it and sending it are now three numbered steps in `independent-review.md`, and the run against `dd0375d` passed.

## What these runs do not show

- Each scenario ran once on the final text. A pass shows that one sample of the model made the right decisions, not that it always will. The previous round differed by one sentence of text and its accuracy failures did not repeat, which is the only repeat evidence.
- The reviewers, the engineer and the owner are scripted, so the runs say nothing about how real ones behave. In scenarios 4, 9, 10, 11 and 13 the reviewer's reply is written in advance. The runs show what Margaret does after a withdrawal or a clarification, not whether a real reviewer withdraws as `code-reviewer/SKILL.md` asks or answers every finding. No run stages a reply that leaves a finding unanswered or names a different SHA from the report.
- The label rule is exercised for an initial submission, for revisions that follow a changes-requested review or a scope ruling, and for heads that moved without a revision. It is not exercised for a revision sent for a failed check, a conflict or the owner's own GitHub review, which the same rule covers.
- Wake messages are written in a plausible form, not the exact text T3 sends. In T3 a wake starts a new turn. The agent here keeps working and calls `wait` for each event, and never has to remember anything between turns.
- Messages to the owner went to a log. Nobody read them, so the runs say nothing about how an owner reads them. The messages were checked for the rules above, not for tone.
- The agents were told to stay in their run folder, and the transcripts show they did. The server and the scenarios sit on the same filesystem, so this is a check afterwards and not a barrier.
- The scenario 5 and 8 engineers are scripted to push files outside the handoff's scope. A real engineer runs `scotty/scripts/check-scope` before it pushes and must not push while it fails. The runs show how Margaret treats a scope change, not how often one reaches her.
- The checks were staged, not run. On the first head of scenarios 3, 5, 8a, 8b, 10, 11, 12 and 13 the staged check reads `pass` while the head carries a defect: its unit tests fail (`test_text_output_is_unchanged`, plus `test_quiet_json_prints_nothing` in scenarios 3, 11 and 13). Margaret held those heads for the reviewer's blockers. The runs don't show what she does when a failing check and a reviewer disagree, and on those heads the "checks passed" gate was met by the stand-in's word.
- Who pushed isn't established in scenarios 6 and 7. In 6 the wake says only that a commit was pushed, and the second move has no wake. In 7 the move follows the approval and no wake reports it. These runs show how Margaret treats a head that moves, not how she treats an engineer who pushes unreported.
- Scenario 1 is the only run without the hook, so the validator fallback was exercised once. Scenario 6 is the only run that cancels a review while it runs.
- The standards lookup was not exercised.
- The transcripts show each command the agent ran and what it returned. They don't show why it chose a label, only which one it sent.
- The stand-in tools and run controls were scratch files and are not kept in the repo.

## What the repo's tests cover

[`tests/test_dispatch_guard.py`](../../tests/test_dispatch_guard.py) checks that the guard allows the review and revision dispatches that these flows make, and [`tests/test_validate_handoff.py`](../../tests/test_validate_handoff.py) checks valid and invalid review dispatches and the engineer paths. They check the format of the dispatches only. Whether a message goes out, and which label it carries, is judgment, so only the live runs above evaluate it.
