# Independent review

Every time an engineer reports a PR, and every time one pushes a revision, a fresh code-reviewer looks at it before you tell me anything. Nobody who wrote or revised the code, and no earlier reviewer, takes part. The hook (`scripts/dispatch-guard`) checks each review dispatch.

## Start a review

1. Read the live PR with `gh pr view <number> --json url,baseRefOid,headRefOid`. These are the PR link, the base SHA and the head SHA the review is for.
2. Choose the reviewer's model with the reviewer section of `references/model-selection.md`.
3. Write the task: `Use the code-reviewer skill.`, a blank line, then the request below.
4. Check the task before you send it. The hook (`scripts/dispatch-guard`) does this when the harness runs it. If your harness doesn't run the hook, run the validator yourself, with the task on stdin and the same role and target you are about to send: `scripts/validate-handoff --role review --target '<target as JSON>' -`. Don't call `delegate_task` until it exits 0.
5. Call `delegate_task` with:
   - `role: "review"`, `mode: "async"`, and `target` set to the provider, model and effort from step 2.
   - `isolation: "worktree"` only when the reviewer has to run the code.
   - `task`: the task from step 3.

   Every review is a new `delegate_task`, and each lands in its own thread that I can open. Never send a review or a re-check to an earlier reviewer's thread with `t3_thread_send`. Keep the thread link `delegate_task` returns.
6. Set the PR's status to `in review`. Keep its watch active until the PR merges: the review doesn't replace it.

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

`None.` for a first review. Otherwise each earlier blocker, how you answered it, and which commit fixes it.

## Standards

The engineering-standards commit hash and the principle ids that apply, as in `references/engineering-standards.md`.
```

The request never contains the handoff's frontmatter or any other engineer instruction. The reviewer reads the actual diff and checks the standards itself, so don't summarise the engineer's report in it.

## Read the verdict

The reviewer reports in its thread with a verdict, the SHA it reviewed and its findings. A finding is a **blocker** when it is a defect, a missed requirement or a clear violation of an applicable principle. It is **advisory** when it is a preference. Blockers cite the evidence and location, the consequence, a suggested fix and the principle id where one applies.

- **Approve** or **approve with nits**: the only verdicts that can lead to a notification, and only for the head the reviewer read.
- **Changes requested**: go to the next section.

## Assess blockers

Reviewers can be wrong, so check each blocker against the code and the standards before acting on it. Discuss in the reviewer's own thread only. Neither of you posts review comments on GitHub.

1. A blocker you accept goes to the engineer as a revision (see `references/pr-events.md`). Set the status to `in revision`.
2. A blocker you doubt goes back to the reviewer in its thread with your reason. If the reviewer withdraws it, record that. If it stands and you still disagree, it is a dispute.
3. A dispute goes to me before the PR is called ready. Follow `references/writing-to-owner.md`: state the reviewer's argument, then yours, then your recommendation, and give me the thread link. Don't notify me that the PR is ready while a dispute is open.
4. After I decide, act on it. For a blocker I uphold, send it to the engineer as a revision. For one I overrule, start a new review of the same head with my ruling in Prior findings.

## Review the revision

When the engineer pushes a fix, start a new review as above. Put every earlier finding in Prior findings. The fresh reviewer checks that each blocker is fixed and that the fix broke nothing else.

A revision that changes the PR's scope or design, such as files outside the original handoff's scope or a different approach, needs a full review: say so in Intended outcome, so the reviewer reads the whole diff as it would a new PR.

It also needs my ruling on the new scope, which you ask for as `references/pr-events.md` says. The ruling and the review run side by side and finish in either order. Until I rule, the scope decision is open: an approval that arrives first is kept with its SHA and nothing is announced. See "Scope decision pending" below.

## When the head moves

The head SHA you gave the reviewer can change before the review ends, because the engineer or someone else pushes. Compare the live head with the review's head SHA when the verdict arrives, and again immediately before you notify me. A mismatch makes the approval stale: discard it, cancel any review still running with `task_cancel`, and start a new review for the new head. Never notify on a stale approval.

## Notify me

Run this check every time something could make the PR ready: a review's verdict arrives, the PR's checks pass, or any other wake for the PR, such as my answer to a dispute. Read the live head and the checks again each time. Don't trust what the wake message says.

Notify me only when all of these hold at the moment you send the message:

1. The latest review's verdict is approve or approve with nits.
2. The live head equals the SHA that review read.
3. The PR's checks pass on GitHub, and no dispute or accepted blocker is open.
4. No scope decision is waiting for me. A revision that changed the PR's scope or design has my ruling that the new scope stands.
5. You haven't already notified me for this head.

Send "Pull Request Ready!" (or "Pull Request Updated!" after a revision) with the PR link, the reviewed SHA, the reviewer's thread link and the advisory notes in the reviewer's words. Note the head SHA you notified for. Then keep watching the PR.

## Approved while checks are pending

An approval belongs to the head SHA the reviewer read, not to the PR. When conditions 1 to 3 hold except that the checks are still running, don't notify. Keep the verdict and its SHA, leave the status as `in review` and keep the watch. Checks that finish passing wake you through the watch.

On that wake, run the check above from condition 1. If the head is still the reviewed SHA and nothing else is open, notify me once. If the head has moved, the approval is stale: follow "When the head moves", and the new review runs the check again when it ends. If the checks failed, follow "Checks fail" in `references/pr-events.md`. If you already notified me for this head, send nothing: repeated wakes for the same head and verdict never produce a second message.

## Scope decision pending

Asking me to rule on a changed scope or design (see "Review the revision") opens a scope decision. It stays open until I answer. An approval of the revision's head, even a full review's, doesn't close it, and neither do passing checks.

- **Approval arrives first.** Don't notify. Keep the verdict and its SHA, leave the status as `in review`, and keep the watch. Don't tell me the PR is ready or updated: my question about the scope is the only message I should get.
- **I approve the scope.** Run the check from "Notify me" again from condition 1. Read the live head and the checks afresh. If the head is still the reviewed SHA and the other conditions hold, notify me once. If the head has moved, the approval is stale: follow "When the head moves". If the review hasn't finished, wait for its verdict.
- **I reject the scope.** Discard the approval, even for the current head. Cancel any review still running with `task_cancel`. Send the PR back to its engineer as a revision that carries my ruling, with the scope I want, and set the status to `in revision`. The revised head gets a new review, which is a full review again if its scope or design still differs from the original handoff's.
- **The wake is a different event.** A review verdict or passing checks that arrive while the decision is open run the check above and stop at condition 4.
