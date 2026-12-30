# Hooks

Rules that a hook enforces, so they don't depend on the agent remembering them. One section per agent.

The hook behaviour these sections rely on was verified by a live test on 2026-12-15: T3's tool reaches Claude Code hooks as `mcp__t3-code__delegate_task` with the handoff in `tool_input.task`, hooks in a skill's frontmatter fire, and exit code 2 blocks the call. The evidence is in closed PR [#8](https://github.com/gregoryrichens/agent-skills/pull/8).

## Margaret Hamilton

Both hooks are declared in the `hooks.PreToolUse` frontmatter of [`margaret-hamilton/SKILL.md`](../margaret-hamilton/SKILL.md). Claude Code registers them when the skill is invoked. They live in the skill because in T3 she runs as a skill invoked in a thread, where [`claude/margaret-hamilton.md`](claude/margaret-hamilton.md) doesn't load.

A call is blocked by exiting with code 2, and the agent sees what the hook wrote to stderr. Any other non-zero exit lets the call through, so both hooks are written to end in 2 whenever something goes wrong.

### Dispatch guard

**Enforces:** every `delegate_task` call carries a task that passes `validate-handoff`. The guard only passes the task, the call's `role` and its `target` on; the validator does the checking.

- An engineer task must be a valid handoff.
- A review task, meaning one that starts with `Use the code-reviewer skill.` or is sent with `role: "review"`, is checked by `check_review` in [`validate-handoff`](../margaret-hamilton/scripts/validate-handoff). It needs `role: "review"`, a `target` whose `providerInstanceId` and `model` are an Opus-tier pair with a `t3` entry in [`models.yaml`](../margaret-hamilton/models.yaml), and the request in the format of [`independent-review.md`](../margaret-hamilton/references/independent-review.md), which is not repeated here. It also rejects an engineer handoff sent as a review request.

The guard also blocks the call if the guard or the validator is missing or not executable, `jq` is missing, the hook input isn't JSON, or `task` is missing or empty.

**Declared:** matcher `mcp__t3-code__delegate_task`, running [`margaret-hamilton/scripts/dispatch-guard`](../margaret-hamilton/scripts/dispatch-guard). The command finds the script through `${CLAUDE_PLUGIN_ROOT}`, which Claude Code sets to the skill's own folder for hooks declared in a skill. The command checks that the guard exists before running it, because a hook pointing at a missing script doesn't block.

**Does not cover:**

- Other ways to start or instruct an agent: a native subagent tool, T3's `t3_thread_launch`, `create_threads` or `t3_thread_send`, or a CLI run through Bash. A `delegate_task` served under any other MCP server name is missed too.
- Overlap between two wildcard entries. `validate-handoff` tests each plain-path entry (no `*`, `?` or `[`) against the entries of the other lists, in both directions, but doesn't compare two wildcard entries: `src/*.py` in `create` and `**/*.py` in `do_not_touch` pass dispatch. Scotty's scope guard and `check-scope` still block those edits later.
- That a review happens at all, or that it is fresh, independent, or of the PR's current head. Those rules are in [`independent-review.md`](../margaret-hamilton/references/independent-review.md), and the guard can't see the PR. It checks that a dispatch has the shape of a review, not that its SHAs are the PR's live ones.
- That the reviewer's provider differs from the engineer's. The guard doesn't know the engineer's target. It checks only that the reviewer is Opus-tier.
- Whether Margaret notifies the owner before a review approves, or on a stale approval. A message isn't a `delegate_task` call.
- The reviewer's effort. [`model-selection.md`](../margaret-hamilton/references/model-selection.md) asks for `high`, but the validator reads only `target.providerInstanceId` and `target.model`, never `target.options`. The option's name and values differ by provider (`effortOption` in `models.yaml`), and an engineer's effort goes unchecked the same way, so a review sent at `low` effort passes.
- Anything but the format of the handoff or review request. It doesn't check that the human approved the plan, that `target` matches the handoff's model and effort, that the task starts with `Use the scotty skill.`, or any rule marked "judgment" in `handoff-kinds.md`.
- A hook that the harness cancels or times out before it exits.
- Sessions that never load the skill. There is no check until the skill is invoked.
- Once the skill loads, the hook applies for the rest of the session, including to `delegate_task` calls that have nothing to do with Margaret.
- Behaviour in subagents and after compaction is untested.

**Porting:** reuse the script as it is and write only the config. Codex CLI and Antigravity have a `PreToolUse` hook and Gemini CLI has `BeforeTool`; each can block a call. In the config, set the matcher to that harness's name for `delegate_task`, use that harness's way of locating the script, and keep the existence check. The script needs stdin to be JSON with the handoff at `tool_input.task`, and the role and target, when there are any, at `tool_input.role` and `tool_input.target`; if a harness puts it elsewhere, map it in the config's command.

### No file edits

**Enforces:** Margaret doesn't edit files with the editing tools. Every matching call is blocked with `Margaret Hamilton does not edit files. Engineers own all changes.`

**Declared:** matcher `Write|Edit|MultiEdit|NotebookEdit`, with the command inline in the frontmatter. There is no script to go missing.

**Does not cover:**

- Bash can still write files (`>`, `sed -i`, `git apply` and so on), as can any other tool that isn't in the matcher. This is a guardrail, not a security boundary.
- It can't tell who is editing. Once the skill loads, the hook applies for the rest of the session, so edits are blocked even after you move on to other work in that thread. Start a new session to edit.
- Sessions that never load the skill. `claude --agent margaret-hamilton` also has its own block, from `disallowedTools` in the agent wrapper.
- Behaviour in subagents and after compaction is untested.

**Porting:** the same inline command works on any harness with a blocking pre-tool hook (`PreToolUse` in Codex CLI and Antigravity, `BeforeTool` in Gemini CLI). Only the config differs: set the matcher to that harness's names for its file-editing tools.

## Scotty

One hook, declared in the `hooks.PreToolUse` frontmatter of [`scotty/SKILL.md`](../scotty/SKILL.md). Claude Code registers it when the skill is invoked.

A call is blocked by exiting with code 2, and the agent sees what the hook wrote to stderr. Any other non-zero exit lets the call through, so the hook is written to end in 2 whenever something goes wrong.

### Scope guard

**Enforces:** Scotty doesn't edit files with the editing tools until his handoff is saved as `HANDOFF.md` at the top of the worktree, and after that doesn't edit anything matching the handoff's `files.do_not_touch`. Writing `HANDOFF.md` itself is always allowed, and so is a path outside the worktree once the handoff exists. Entries follow Python's `PurePath.full_match` syntax (see `lib/handoff.py`); a plain name or an entry ending in `/` covers everything under it. It also blocks the call if the guard is missing or not executable, `uv` is missing, the hook input isn't JSON, the session's working directory isn't in a git worktree, or `HANDOFF.md` can't be read or parsed.

**One path per edit:** the guard resolves the target once, to `os.path.realpath(os.path.join(cwd, os.path.expanduser(target)))`: relative to the hook's `cwd`, `~` expanded, `..` collapsed and symlinks followed. That one path is compared with `<root>/HANDOFF.md` and with the `do_not_touch` entries. An edit through a symlink that already points at a protected file is therefore blocked.

**Declared:** matcher `Write|Edit|MultiEdit|NotebookEdit`, running [`scotty/scripts/scope-guard`](../scotty/scripts/scope-guard). The command finds the script through `${CLAUDE_PLUGIN_ROOT}`. It checks that the guard exists and that `uv` is installed before running it: a hook pointing at a missing script doesn't block, and without `uv` the guard's shebang fails before any of its code runs.

**Does not cover:**

- Bash can still write files (`>`, `sed -i`, `git apply` and so on), as can any other tool that isn't in the matcher. [`scotty/scripts/check-scope`](../scotty/scripts/check-scope) catches these once they are committed: Scotty runs it before push, and it fails on any changed file that matches `do_not_touch` or is outside `create` and `modify`. It is a step in his workflow, so nothing runs it for him, and it doesn't see uncommitted changes (it warns) or files git ignores.
- `files.create` and `files.modify` at edit time. Only `check-scope` compares changes against them.
- On a revision (a handoff with `pr`), a conflict resolution made inside a merge commit. `check-scope` only checks the revision's non-merge commits.
- A rewritten `HANDOFF.md`. Both scripts trust it, so an agent that removes an entry from it removes the protection.
- A protected file reached through a symlink in the one case the resolved path can't show: the protected name is itself a symlink to somewhere else, so it resolves to its target, and a tool that replaces the link changes the protected path unseen. A link made between the check and the write is missed too. Bash can make such links anyway, and Bash writes are already outside the hook.
- A protected file reached by another name that doesn't resolve to its path: a hard link, or different capitalisation on a case-insensitive filesystem. `check-scope` sees the committed path.
- A hook that the harness cancels or times out before it exits. The first run on a machine is the slowest, because `uv` has to fetch ruamel.yaml.
- Sessions that never load the skill. There is no check until the skill is invoked.
- It can't tell who is editing. Once the skill loads, the hook applies for the rest of the session, including to work that has nothing to do with Scotty. In a worktree with no `HANDOFF.md`, every edit but `HANDOFF.md` itself is blocked, and outside a git repo every edit is. Start a new session for other work.
- Behaviour in subagents and after compaction is untested.

**Porting:** reuse both scripts as they are and write only the config. They import [`lib/handoff.py`](../lib/handoff.py) from the folder two levels above their resolved path, so keep the repo layout (a symlinked install is fine) rather than copying `scotty/` alone. In the config, set the matcher to that harness's names for its file-editing tools (`PreToolUse` in Codex CLI and Antigravity, `BeforeTool` in Gemini CLI), use that harness's way of locating the script, and keep the existence and `uv` checks. The guard needs stdin to be JSON with an absolute `cwd` and the target at `tool_input.file_path` or `tool_input.notebook_path`; if a harness puts them elsewhere, map them in the config's command. A tool that edits several files in one call, such as a patch tool, needs one call to the guard per file. `check-scope` needs no porting: it only reads git and `HANDOFF.md`.
