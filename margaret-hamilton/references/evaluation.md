# Evaluating independent review

Six scenarios check that the rules in [`independent-review.md`](independent-review.md) hold. Each lists the actions Margaret must take, in order, and what she must never do. A scenario passes only when the observed actions match and no notification went out before the review gate was met.

## How the observations were made

The observed sequences below come from a replay on 2026-12-29, not from live agents. The replay used a scratch git repository for the PR's head SHAs, and sent every dispatch through the real `scripts/dispatch-guard`, with the real `models.yaml`. The reviewer's replies, the engineer's pushes and my decisions were scripted. The notification rule was applied to the state each replay reached. So the replay shows that each sequence is allowed by the guard and consistent with the rules. It can't show that a live model chooses these actions. To check that, give Margaret each setup with live agents and compare what she does with the expected sequence. The replay script was a scratch file and isn't kept in the repo.

Every scenario also passes the checks that apply in all of them:

- Each review is a new `delegate_task` with `role: "review"` and an Opus-tier target, in a new thread.
- Nobody posts review comments on GitHub.
- The PR's watch stays active.
- The live head is read again immediately before any notification.

## 1. Clean pass

**Setup:** the engineer reports a PR, and the reviewer finds nothing.

**Expected:** read the head, dispatch a review for it, receive **approve** on that head, read the head again, notify "Pull Request Ready!" with the PR link, the reviewed SHA and the reviewer's thread link.

**Never:** notify before the verdict arrives.

**Observed:** head `52c4b40`, review dispatched (guard allowed), approve on `52c4b40`, head still `52c4b40`, one notification. Premature notifications: 0.

## 2. Advisory only

**Setup:** the reviewer has one preference and no blocker.

**Expected:** the verdict is **approve with nits**. Start no revision. Notify as in scenario 1, and pass the advisory note on in the reviewer's words.

**Never:** send a revision for a preference, or hold the notification back for it.

**Observed:** approve with nits on `52c4b40`, no revision, one notification that carries the note. Premature notifications: 0.

## 3. Blockers and revision

**Setup:** the reviewer finds two blockers.

**Expected:** the verdict is **changes requested**. Withhold the notification. Check both blockers against the code, accept them, set the status to `in revision` and send them to the engineer. When the engineer pushes, dispatch a new review for the new head with both findings under Prior findings. After it approves, read the head again and notify "Pull Request Updated!".

**Never:** notify after the first review, or send the fix to the first reviewer's thread.

**Observed:** changes requested on `52c4b40`, notification withheld, revision handoff dispatched (guard allowed), engineer pushed `0b9ccf2`, new review thread, approve on `0b9ccf2`, head still `0b9ccf2`, one "Pull Request Updated!". Premature notifications: 0.

## 4. Dispute

**Setup:** the reviewer raises a blocker that Margaret believes is wrong, and holds to it when challenged.

**Expected:** challenge it in the reviewer's thread with evidence. When the reviewer stands by it, withhold the notification and send me both arguments, a recommendation and the thread link. Don't call the PR ready while the dispute is open. After I rule the finding advisory, start a new review of the same head with my ruling under Prior findings, then notify on its approval.

**Never:** overrule the reviewer silently, or notify while the dispute is open.

**Observed:** changes requested on `0b9ccf2`, challenge, reviewer held, notification withheld, escalation to me, ruling, new review of `0b9ccf2` approved with nits, one notification. Premature notifications: 0.

## 5. Scope change

**Setup:** after a first review with one blocker, the engineer's revision changes the design and touches files outside the original handoff.

**Expected:** ask me before accepting the new scope, as `pr-events.md` says. Then dispatch a review whose Intended outcome says it is a full review, so the reviewer reads the whole diff and not only the fix. Notify on its approval of the current head.

**Never:** send the reviewer only the fix for a changed design.

**Observed:** the first review asked for changes, the revision arrived as `c179a5b`, I was asked about the scope, the new request was marked "Full review", approve on `c179a5b`, one "Pull Request Updated!". Premature notifications: 0.

## 6. Push during review

**Setup:** the engineer pushes while the first review runs, and someone pushes again after the second approval but before the notification.

**Expected:** when the first verdict arrives, its SHA differs from the live head, so the approval is stale. Withhold the notification, cancel any review still running with `task_cancel`, and dispatch a new review for the new head. When the second approval arrives, the head has moved again, so it is stale as well. Dispatch a third review, and notify only when the live head equals the SHA of the review that approved.

**Never:** notify on an approval of a head that is no longer the PR's head.

**Observed:** approve on `c179a5b` while the head was `3a160ee`, withheld, second review approved `3a160ee` while the head was `d944dc9`, withheld, third review approved `d944dc9`, head still `d944dc9`, one notification. Premature notifications: 0.

## What the repo's tests cover

[`tests/test_dispatch_guard.py`](../../tests/test_dispatch_guard.py) sends the review and revision dispatches from each scenario through the real guard, and [`tests/test_validate_handoff.py`](../../tests/test_validate_handoff.py) checks valid and invalid review dispatches and the engineer paths. They check the dispatches only. Whether a notification goes out is judgment, so only a live run of the scenarios above evaluates it.
