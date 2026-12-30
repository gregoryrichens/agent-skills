# Independent review

Every time an engineer reports a PR, and every time one pushes a revision, a fresh code-reviewer looks at it before you tell me anything. Nobody who wrote or revised the code, and no earlier reviewer, takes part. The hook (`scripts/dispatch-guard`) checks the format of each review dispatch. [`agents/HOOKS.md`](../../agents/HOOKS.md) lists what it checks and what it can't.

## Start a review

1. Read the live PR with `gh pr view <number> --json url,baseRefOid,headRefOid`. These are the PR link, the base SHA and the head SHA the review is for.
2. Choose the reviewer's model with the reviewer section of `references/model-selection.md`.
3. Write the task: `Use the code-reviewer skill.`, a blank line, then the request below.
4. Check the task before you send it. The hook (`scripts/dispatch-guard`) does this when the harness runs it. If your harness doesn't run the hook, run the validator yourself, with the task on stdin and the same role and target you are about to send: `scripts/validate-handoff --role review --target '<target as JSON>' -`. Don't call `delegate_task` until it exits 0.
5. Call `delegate_task` with:
   - `role: "review"`, `mode: "async"`, and `target` set to the provider, model and effort from step 2.
   - `isolation: "worktree"` only when the reviewer has to run the code.
   - `task`: the task from step 3.

   Every review is a new `delegate_task`, and each lands in its own thread that I can open. Never send a review or a re-check to an earlier reviewer's thread with `t3_thread_send`. Only a challenge, or a request to complete an incomplete re-review (see "Review the revision"), goes there. Keep the thread link `delegate_task` returns.
6. Set the PR's status to `in review`. It stays `in review` until the PR merges or a revision starts, which covers the review, the wait for the checks and my own reading. The head SHA you last told me about shows whether I have been told. Keep the PR's watch active until it merges: the review doesn't replace it.

## The review request

The task has these sections, in this order, and `validate-handoff` rejects a task that lacks one:

```markdown
## Pull request

- Link: https://github.com/owner/repo/pull/12
- Base: <40-character SHA from step 1>
- Head: <40-character SHA from step 1>

## Intended outcome

What the PR is for, in your words.

## Requirements

The handoff's Goal and Constraints, and any done checks, as a list the reviewer can tick off.

## Prior findings

`None.` for a first review. Otherwise each earlier blocker and how it ended: fixed in which commit, withdrawn by the reviewer, or overruled by me.

## Standards

The engineering-standards commit hash and the principle ids that apply, as in `references/engineering-standards.md`.
```

The request never contains the handoff's frontmatter or any other engineer instruction. A quoted example or a horizontal rule is fine. The reviewer reads the actual diff and checks the standards itself, so don't summarise the engineer's report in it.

## Read the verdict

The reviewer reports in its thread with a verdict, the SHA it reviewed and its findings. A finding is a **blocker** when it is a defect, a missed requirement or a clear violation of an applicable principle. It is **advisory** when it is a preference. Blockers cite the evidence and location, the consequence, a suggested fix and the principle id where one applies.

- **Approve** or **approve with nits**: the only verdicts that can lead to a notification, and only for the head the reviewer read.
- **Changes requested**: go to the next section.

## Assess blockers

Reviewers can be wrong, so check each blocker against the code and the standards before acting on it. Discuss in the reviewer's own thread only. Neither of you posts review comments on GitHub. Settle each blocker in one of these ways:

- **Accept it.** Send it to the engineer as a revision (see `references/pr-events.md`) and set the status to `in revision`.
- **Challenge it.** Send the reviewer your reason in its thread. The reviewer either withdraws the blocker or stands by it. Record which.
- **Dispute it.** A blocker the reviewer stands by, and you still doubt, goes to me. Follow `references/writing-to-owner.md`: state the reviewer's argument, then yours, then your recommendation, and give me the thread link. After I decide, a blocker I uphold is accepted, and one I overrule is settled with my ruling recorded.

A withdrawn or overruled blocker needs no code change, but it doesn't make the PR ready.

- **You accepted none.** Every blocker was withdrawn or overruled. A withdrawal isn't an approval: the verdict on record is still changes requested, and a reviewer's reply in its thread isn't a new verdict. Start a new review of the same head, with each withdrawal and ruling in Prior findings. Only that review's verdict can allow a notification.
- **You accepted some.** The engineer's fix gets the new review, as below, and its Prior findings list the withdrawn and overruled blockers too.

## Review the revision

When the engineer pushes a fix, start a new review as above. Put every earlier finding in Prior findings. The fresh reviewer checks that each blocker is fixed and that the fix broke nothing else.

A re-review is incomplete when its report doesn't say what became of each prior finding. Treat it as no verdict yet, and tell me nothing. In the reviewer's own thread, ask for what is missing, with its evidence for each finding, and for the SHA it checked. That is a clarification, not a new review. If the answer names the head the reviewer first read and that is still the live head, the completed report is the review's verdict. Otherwise follow "The head moved" below.

A revision that changes the PR's scope or design, such as files outside the original handoff's scope or a different approach, needs a full review: say so in Intended outcome, so the reviewer reads the whole diff as it would a new PR.

It also needs my ruling on the new scope. Read the diff of the added files first, and say whether the plan or handoff foresaw them or not. Then ask me following `references/writing-to-owner.md`: what changed beyond the handoff, the engineer's reason, and your recommendation. The ruling and the review run side by side and finish in either order.

## When to notify me

This is the only place that decides whether to tell me a PR is ready. Run it each time something could make the PR ready: a verdict arrives, the PR's checks pass, I answer a dispute or a scope question, or any other wake for the PR. Read the live head and the checks each time, and again just before you send. Make that last read its own action and decide only after its result returns: never read and send in one command. Don't trust what a wake message says.

The message's label follows the submission it announces. "Pull Request Ready!" announces the engineer's initial submission: you have sent the engineer no revision for this PR, however often its head moved. "Pull Request Updated!" announces the PR once you have sent its engineer a revision, even if I never received a ready message for it. A checks-passed wake, a reviewer's answer to your clarification or my ruling doesn't change the label. Send it only when all of these are true:

- **Approved.** The latest review's verdict is approve or approve with nits, and a re-review says what became of every prior finding.
- **Current.** The live head is the SHA that review read.
- **Checks passing.** The PR's checks pass on GitHub.
- **Nothing open.** No blocker you accepted, no dispute, and no scope decision is waiting for me.
- **Not told yet.** You haven't already told me about this head.

The message has the PR link, the reviewed SHA, the reviewer's thread link and a summary of the advisory notes, in your own words and marked as the reviewer's. Claim only what the report establishes: never say the reviewer confirmed, checked or found something its report doesn't say. Give a result only when the report gives it: a report that says the reviewer ran the tests doesn't say they passed. Note the SHA you told me about, and keep watching the PR.

When one of them is false, send no ready or updated message. Do this instead:

- **No verdict yet, a re-review that is incomplete, or changes requested.** Wait for the review, ask for what is missing as in "Review the revision", or follow "Assess blockers". If the checks pass meanwhile, record that.
- **The head moved.** The approval is stale: the PR changed after the reviewer read it. Discard the approval, cancel any review still running with `task_cancel`, and start a new review of the new head. Its verdict runs this check again.
- **The checks are still running.** An approval belongs to the SHA the reviewer read, so keep it with that SHA. Leave the status `in review` and keep the watch. When the checks pass, you are woken: run this check again.
- **The checks failed.** Follow "Checks fail" in `references/pr-events.md`.
- **An accepted blocker or a dispute is open.** Wait for the revision or my ruling, then run this check again.
- **A scope decision is waiting.** Keep the approval and its SHA and leave the status `in review`. An approval of the revision, even a full review's, doesn't close the decision, and neither do passing checks. You may tell me you are still waiting for my ruling, but send nothing that says the PR is ready or updated. When I approve the scope, run this check again. When I reject it, discard the approval even if the head is current, cancel any review still running, and send the PR back to its engineer as a revision that carries my ruling. Set the status to `in revision`. The new head gets a new review, a full one if its scope or design still differs from the original handoff's.
- **You already told me about this head.** Send nothing. A repeated wake for the same head and verdict never produces a second message.
