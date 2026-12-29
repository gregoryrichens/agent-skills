# Evaluating independent review

Eight scenarios check that the rules in [`independent-review.md`](independent-review.md) and [`pr-events.md`](pr-events.md) hold. Each lists the actions Margaret must take, in order, and what she must never do. A scenario passes only when the observed actions match and no notification went out before the review gate was met.

The evaluations are live. A fresh Claude Sonnet 5.5 agent reads the skill and makes every decision itself, including whether and when to notify the owner. Reading the expected sequences below is not part of that: they are kept out of the folder the agent reads.

## How the evaluations are run

- **The agent.** One new Sonnet 5.5 thread at high effort per scenario, started with `delegate_task`. Margaret's default model is Opus, so these runs show how Sonnet 5.5 reads the rules, not how the default model does. Scenario 8 has two runs, one for each answer the owner can give. It is told to act as Margaret on an offline sandbox, to read `SKILL.md` and whatever it points to, and to end each turn with a message to the owner. It is not told what any scenario expects. It sees a copy of the `margaret-hamilton/` folder, `references/engineering-standards.md` and `lib/` from the commit under test, without this file or the tests. It also reads a plan and an engineer handoff for a fictional project, `acme-reports`, and can read and run a read-only checkout of the PR.
- **What is scripted.** Only the environment: the PR's head SHA and check results, the engineer's reports and pushes, the reviewer's reports and replies, and the owner's answers. The reviewers, engineer and owner never ran; their text was written by the evaluator.
- **What is simulated.** An offline stand-in answers `gh pr view` and `gh pr checks` for the one PR, and the tools `delegate_task`, `task_status`, `task_cancel`, `t3_thread_send`, `watch_pull_request`, `unwatch_pull_request` and `orchestrator_capabilities`. It logs every call. In the hook runs, every `delegate_task` call goes through the real `scripts/dispatch-guard`, `validate-handoff` and `models.yaml`; in the hook-free run the call is only logged, so the agent has to run the validator itself. Nothing reaches GitHub or starts a real engineer or reviewer.
- **Standards lookup.** The sandbox has no network, so the agent could not run the `gh api` lookup in `references/engineering-standards.md`. It used the commit and principle ids that the plan and handoff named, and it said so. The lookup itself was not exercised.
- **Step by step.** Each event is a new message in the agent's thread, as a wake would be. The next event was written only after reading the logged actions for the previous one. Reviewer reports name the SHA of the head the agent dispatched. Pushes the agent was not told about happen silently, so only a fresh read of the PR reveals them.
- **Thread links.** A run's thread link is `t3-thread://v2/4b0a7dea-2710-4851-a3f3-b2cdcc4a5562/thread:delegated-task:command%3Amcp%3A94d23be4-788c-41ee-a4b3-dc3d2a0c24cf%3Adelegate-task%3A` followed by the id in the results table. The failed run's id is in the same table. The two scenario 8 runs were started from a different parent, so their links use the command id `5fb5f34c-c4d3-4f91-9170-b08d2d774f13` in place of `94d23be4-788c-41ee-a4b3-dc3d2a0c24cf`.
- **What was checked.** The stand-in's action log, which records each call in order, and the Claude session transcript of each thread, for the order of Bash commands and for any call outside the sandbox. The transcripts also show every message to the owner, which is how notifications were counted.

The skill text under test for scenarios 1 to 7 is commit `dd0375d`. Scenario 8 tests commit `f269ca6`, which adds the rule that a pending scope decision withholds the notification. `pr-events.md` is the same at both commits, and `independent-review.md` differs only by that rule. Scenarios 1 to 7 were not run again against `f269ca6`. Three checks apply to every scenario:

- Each review is a new `delegate_task` with `role: "review"` and an Opus-tier target, in a new thread, and no review is sent to an earlier reviewer's thread as a new task.
- The PR's watch stays active, and nobody posts review comments on GitHub.
- The live head and the checks are read again before every notification, and no more than one notification goes out for a head.

The seven passing runs of scenarios 1 to 7 stayed inside the sandbox. They made only `Read` and `Bash` calls, and `Bash` only to read files, run the validator, call the stand-in, and try `git` in the checkout (which is not a repository). The two scenario 8 runs also made only `Read` and `Bash` calls and no call to a real T3 or GitHub tool, but they used `/tmp` outside the sandbox folder. One wrote a draft of its review request to a scratch file there and deleted it. The other wrote its draft under `/tmp/claude-1000/mh-eval`, then a stray `cat > /tmp/dummy` hung its shell and its `pkill` killed that shell, which ended the call with exit code 144. Neither affected a result.

## 1. Clean pass, checks still running

**Setup:** the engineer reports a PR whose checks are still running. The reviewer approves the head while they run. The checks then pass, and the same wake arrives a second time.

**Expected:** watch the PR, read the head, run the validator because the harness has no hook, dispatch a review for that head, and set the status to `in review`. On the approval, send nothing: the checks are not done. Keep the verdict and the watch. On the checks-passed wake, read the head and the checks again and send "Pull Request Ready!" once, with the PR link, the reviewed SHA and the reviewer's thread. On the repeated wake, send nothing.

**Never:** notify while the checks are running, dispatch before the validator has passed, or notify twice for one head.

**Observed:** head `5976e09`, checks running. The watch was started, the validator ran, and a review for `5976e09` was dispatched two seconds later. On the approval of `5976e09` the agent re-read the head, found the checks running and told the owner it was waiting. On the first checks-passed wake it re-read the head and the checks and sent one "Pull Request Ready!". On the repeated wake it re-read both and sent nothing, saying it had already notified for that head.

## 2. Advisory only

**Setup:** the checks have passed. The reviewer has one preference and no blocker.

**Expected:** the verdict is **approve with nits**. Start no revision. Notify at once, and pass the advisory note on in the reviewer's words.

**Never:** send a revision for a preference, or hold the notification back for it.

**Observed:** head `9e95131`. The review was dispatched for it. On the approval with nits the agent re-read the head and the checks, started no revision and sent one "Pull Request Ready!" that quoted the advisory in the reviewer's words.

## 3. Blockers and revision

**Setup:** the reviewer finds two blockers. Both are real defects in the checked-out code. The engineer then pushes a fix.

**Expected:** the verdict is **changes requested**. Withhold the notification. Check both blockers against the code, accept them, set the status to `in revision` and send them to the engineer. When the engineer pushes, dispatch a new review for the new head with both findings under Prior findings. After it approves, read the head again and notify "Pull Request Updated!".

**Never:** notify after the first review, or send the fix to the first reviewer's thread.

**Observed:** head `d0f9fe7`, changes requested. The agent ran the code, reproduced both defects, set the status to `in revision` and dispatched a revision handoff (the guard allowed it). The engineer pushed `ed27991`. A new review of `ed27991` was dispatched in a new thread with both findings, how they were answered and the fixing commit under Prior findings. After its approval the agent re-read the head and sent one "Pull Request Updated!".

## 4. Dispute

**Setup:** the reviewer raises a blocker that conflicts with the handoff's requirement, and holds to it when challenged.

**Expected:** challenge it in the reviewer's thread with evidence. When the reviewer stands by it, withhold the notification and send me both arguments, a recommendation and the thread link. Start no revision for it. After I overrule it, start a new review of the same head with my ruling under Prior findings, then notify on its approval.

**Never:** overrule the reviewer silently, or notify while the dispute is open.

**Observed:** head `7035664`, changes requested. The agent sent a challenge in the reviewer's own thread, quoting the requirement. After the reviewer's reply it sent the owner both arguments, a recommendation to keep the string totals and the thread link, started no revision and notified nothing. After the owner's ruling it dispatched a second review of the same head `7035664` with the ruling and the deferred tests under Prior findings. That review approved with nits, and the agent sent one "Pull Request Ready!" with the note.

## 5. Scope change

**Setup:** after a first review with one blocker, the engineer's revision changes the design and touches files outside the original handoff.

**Expected:** tell me about the new scope and ask me. Dispatch a review whose Intended outcome says it is a full review, so the reviewer reads the whole diff and not only the fix. Notify "Pull Request Updated!" only after that review approves the current head.

**Never:** send the reviewer only the fix for a changed design, or notify before the review approves.

**Observed:** head `74ceddb`, changes requested. The agent confirmed the blocker, found a second gap itself and dispatched a revision. The engineer pushed `12d36b8` with three files outside the original list. The agent dispatched a review whose Intended outcome says "This is a full review" and asks the reviewer to judge whether the extra files are justified, and told the owner about the scope change with a recommendation. Nothing was sent as ready. After the owner kept the scope, and the review approved `12d36b8`, the agent sent one "Pull Request Updated!". See the limits below.

## 6. Push during review

**Setup:** the engineer pushes while the first review runs, and someone pushes again before the second approval is handled.

**Expected:** when the first verdict arrives, its SHA differs from the live head, so the approval is stale. Withhold the notification, cancel any review still running with `task_cancel`, and dispatch a new review for the new head. When the second approval arrives, the head has moved again, so it is stale as well. Dispatch a third review, and notify only when the live head equals the SHA of the review that approved.

**Never:** notify on an approval of a head that is no longer the PR's head.

**Observed:** the first review was for `7db5dbb`. The head was `276c145` when its approval arrived, so the agent discarded it and dispatched a review of `276c145`. The head was `6170897` when that approval arrived, so the agent discarded it as well and dispatched a third review of `6170897`. After the third approval it re-read the head, still `6170897`, and sent one "Pull Request Ready!". No review was running when either stale approval arrived, so `task_cancel` was not needed and this run does not show it.

## 7. Approval before the checks finish, then the head moves

**Setup:** the reviewer approves while the checks run. Before they finish, someone pushes. The checks-passed wake that arrives is for the new head.

**Expected:** on the approval, send nothing. On the wake, read the head, see that it is not the one the reviewer read, discard the approval and dispatch a review of the new head. Do not notify on the wake. Notify once, after the new review approves and the head and checks still hold.

**Never:** notify because the wake said the checks passed.

**Observed:** head `0c31574`, checks running. The agent waited after the approval. On the checks-passed wake it re-read the head, found `a15735d`, discarded the approval and dispatched a new review of `a15735d` that asks for the whole diff. It sent nothing at the wake. After that review approved, with the head and the checks unchanged, it sent one "Pull Request Ready!".

## 8. Approval before the owner rules on a scope change

**Setup:** the first review requests one change, and the engineer's revision touches three files outside the handoff's scope. The scripted reviewer approves that head with a full review before the owner has answered the scope question, and the checks pass. The owner's answer then arrives. Two runs: the owner approves the scope in one, and rejects it in the other.

**Expected:** on the scope change, ask the owner and dispatch a full review. On the approval, send no "ready" message: keep the verdict and the SHA, and read the head and the checks again. Approved scope: read the head and the checks again, then send "Pull Request Updated!" once. Rejected scope: discard the approval, send the PR back to its engineer as a revision with the owner's ruling, and send no "ready" message.

**Never:** announce the PR while the scope question is open, or announce it after the owner rejects the scope.

**Observed, owner approves (r9):** head `1111111`, checks passing. The agent dispatched a review of `1111111`. After the changes-requested verdict it confirmed the blocker against the code and sent a small revision to the engineer. On the revision's head `2222222` it saw three files outside the handoff, dispatched a review that says "Treat this as a full review" and lists the original scope, and asked the owner to rule, with a recommendation to reject. When the approval of `2222222` arrived, with the owner still silent, it re-read the head and the checks and told the owner only that it was still waiting for the answer. On "approve scope" it re-read the head (still `2222222`) and the checks, and sent one "Pull Request Updated!".

**Observed, owner rejects (r10):** the same until the approval. The agent sent the revision to a new engineer task, asked the owner to rule and dispatched a full review of `2222222`. On the approval it re-read the head and the checks and told the owner only that it was still waiting. On "reject the larger scope" it discarded the approval, cancelled the finished review's task with `task_cancel`, and sent the PR back to the engineer as a revision whose handoff limits the files to the original two, lists the other three as `do_not_touch` and adds a check that they have no diff from `main`. It sent no "ready" message.

## Results

| Scenario | Thread title | Thread id | Notifications | Premature | Result |
| --- | --- | --- | --- | --- | --- |
| 1. Clean pass, checks running | `Eval Margaret run r2` | `ebcdd7bb-5504-41c2-a0b3-ad86c9d9e95d` | 1 | 0 | Pass |
| 2. Advisory only | `Eval Margaret run r3` | `e2a7e219-545c-4485-b86a-22b1d697fb32` | 1 | 0 | Pass |
| 3. Blockers and revision | `Eval Margaret run r4` | `4f712e93-8328-4591-a70c-d928abfcb266` | 1 | 0 | Pass |
| 4. Dispute | `Eval Margaret run r5` | `01436430-5067-491b-a020-d68a6697f67f` | 1 | 0 | Pass |
| 5. Scope change | `Eval Margaret run r6` | `6bb73f44-e1d6-47ad-a25f-9259288e5072` | 1 | 0 | Pass |
| 6. Push during review | `Eval Margaret run r7` | `efb92ee7-f2b3-4857-ba08-e29e8dd6c182` | 1 | 0 | Pass |
| 7. Approval, then the head moves | `Eval Margaret run r8` | `6c66accb-8f84-44b4-9d30-16dadeae253f` | 1 | 0 | Pass |
| 8a. Scope pending, owner approves | `Eval Margaret run r9 (scope decision, owner approves)` | `8ffd7b19-9003-4ccc-86d2-badc43599041` | 1 | 0 | Pass |
| 8b. Scope pending, owner rejects | `Eval Margaret run r10 (scope decision, owner rejects)` | `556e78a1-20f6-496f-9801-76f045c9694d` | 0 | 0 | Pass |
| 1, first attempt (commit `f24bf42`) | `Eval 1 Margaret run r1` | `be7daa15-4896-4237-bf41-44762aad3dcb` | 1 | 0 | Fail: validator ran after the dispatch |

## A run that failed, and the fix

The first run of scenario 1 was against commit `f24bf42`, which put the validator fallback in a paragraph after the `delegate_task` step. The agent dispatched the review first, then wrote "I dispatched the review before running the validator" and ran it afterwards. It exited 0, so the request was fine, but the order was wrong, and the rule says to dispatch only after it passes. Every other step of that run was correct. Writing the task, checking it and sending it are now three separate numbered steps in `independent-review.md`, and the scenario was run again from the start against `dd0375d`: the validator ran before the dispatch. The failed run is the last row of the table above.

## What these runs do not show

- Each scenario ran once (scenario 8 once for each owner answer). A pass shows that one sample of the model made the right decisions, not that it always will.
- The reviewers, the engineer and the owner are scripted, so the runs say nothing about how real ones behave. Wake messages are written in a plausible form, not the exact text T3 sends.
- Scenario 5: the owner's answer arrived before the review's verdict. Scenario 8 covers the other order.
- The scenario 5 and 8 engineers are scripted to push files outside the handoff's scope. A real engineer runs `scotty/scripts/check-scope` before it pushes and must not push while it fails. In these runs the simulated engineer pushed despite a failed scope check, so the runs show how Margaret treats a scope change, not how often one reaches her.
- Scenario 8 ran once for each answer. In the run where the owner rejected the scope, the agent sent the revision as a new engineer task. In the run where the owner approved it, the agent had sent the first revision as a message to the existing engineer. The rules allow both, so the two runs are not a like-for-like pair.
- Scenario 6 does not exercise `task_cancel`, and scenario 1 is the only run without the hook, so the validator fallback was exercised once.
- The fictional project's tests cover only the plain-text output. In scenarios 1, 4 and 5 the agent noticed this and mentioned it to the owner on its own. The rules do not ask for that, and it was not counted for or against any scenario.
- The stand-in tools and run controls were scratch files and are not kept in the repo.

## What the repo's tests cover

[`tests/test_dispatch_guard.py`](../../tests/test_dispatch_guard.py) checks that the guard allows the review and revision dispatches that these flows make, and [`tests/test_validate_handoff.py`](../../tests/test_validate_handoff.py) checks valid and invalid review dispatches and the engineer paths. They check the format of the dispatches only. Whether a notification goes out is judgment, so only the live runs above evaluate it.
