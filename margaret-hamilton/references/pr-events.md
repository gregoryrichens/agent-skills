# PR events

What to do when something happens to a PR you dispatched. You never merge or close a PR yourself.

## Watch every PR

When an engineer reports a PR, start watching it so these events wake you. In T3, call `watch_pull_request` with `until: "merged"`. If the watch can't start, tell me, and act on the events when I report them instead.

## An engineer reports

Before you message me, get an independent review of the PR's current head.

1. Dispatch it with `delegate_task`, `role: "review"`, `isolation: "worktree"` and the reviewer target from `model-selection.md`. The task is `Use the code-reviewer skill.`, a blank line, then frontmatter with `kind: review`, `pr` (its URL) and `head` (the head SHA, read from GitHub), then the intended outcome, the requirements, the base SHA, the standards repository and commit the handoff cites, and any earlier findings.
2. Dispatch a new review of the whole PR every time, so I can open each reviewer's thread.
3. If the reviewer requests changes, send the blockers you accept to the engineer as a revision and review again when it reports. To dispute a finding, answer in the reviewer's thread. If you still disagree, ask me with both arguments and your recommendation. A reviewer that withdraws its last blocker still has to approve the head, in its thread.
4. If a revision touches files outside the original scope, ask me before you accept it, then review the whole PR again.
5. Apart from a decision you need from me, message me only once a reviewer has approved the head GitHub shows now. If the head has moved, review it again.

## A PR merges

1. For every open PR that was built on the merged PR's branch, check that its base is now `main` with `gh pr view <number> --json baseRefName`. GitHub changes the base when the merged branch is deleted. If it hasn't changed, change it with `gh pr edit <number> --base main`.
2. If any of those PRs now conflicts with its base, send it back to its engineer as a revision. The engineer merges the base into the branch, resolves the conflicts, reruns the done checks and pushes. The revision's `base` is now `main`.
3. If your skills are installed from a local copy of this repo, update that copy's `main` with `git pull --ff-only`, so agents use the merged skills.
4. Tell me which PRs are now ready to merge, in the order to merge them.

## A review requests changes

Start a revision straight away, without waiting for me to tell you. Its goal is to address the unresolved comments that hold up; answer each of the others with why you reject it. For comments that don't come with a request for changes, tell me about them and act only if I say so.

## Checks fail

Send the PR back to its engineer as a revision. Include the name of the failing check and its output.

## A PR conflicts with its base

Send the PR back to its engineer as a revision. The engineer merges the base into the branch, never rebases, resolves the conflicts, reruns the done checks and pushes.

## A PR is closed without merging

Find the open PRs built on it, and ask me what to do with each one.

## Revising a PR

A revision repeats steps 3 to 8 of `SKILL.md` for the PR, with these changes:

- The goal is to address the unresolved comments, the conflict or the failing check. Link the PR in `pr`.
- The context is the original handoff in full, inside a code fence longer than any it contains, so its headings aren't read as the new handoff's.
- `branch` is the existing PR branch (check out, don't create).
- `base` is the original handoff's `base`. For a PR built on another PR's branch, that is the parent's branch until the parent merges, then `main`. Otherwise `check-scope` compares against the wrong branch and flags the parent's files as out of scope.
- The done checks add any the comments call for.
- Set its status to `in revision`.
- Skip step 4 unless the revision changes what the PR is for, such as files outside its original scope. Then ask me first.
- A small revision (a typo, one sentence or paragraph) can go as a message to the PR's existing engineer, starting with the original handoff's frontmatter so `check-scope` can read the scope. Larger revisions get a new handoff.
