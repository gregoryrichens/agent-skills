# Hook probe results

Run on 2026-12-15, live, inside a T3 Code Claude Code session (session `a4037749-cdbc-46c2-bf16-f6ec1f63f180`, Claude Sonnet 5.5, `--permission-mode=bypassPermissions`).

`claude --version`:

```
2.1.347 (Claude Code)
```

## Answers

**Q1** Can a `PreToolUse` hook see and block T3's `delegate_task`? **Yes.** The exact `tool_name` is `mcp__t3-code__delegate_task`.

The call used the valid target from the handoff (`claudeAgent` / `claude-haiku-5-5` / effort `low`). It was made once, was blocked before it ran, and returned no `taskId`, so there was nothing to cancel.

Log lines. Both the `.*` logger (`mode: log`) and the exact-name matcher (`mode: delegate`) fired:

```json
{"mode":"log","hook_event_name":"PreToolUse","tool_name":"mcp__t3-code__delegate_task","tool_input_keys":["isolation","mode","target","task"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
{"mode":"delegate","hook_event_name":"PreToolUse","tool_name":"mcp__t3-code__delegate_task","tool_input_keys":["isolation","mode","target","task"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
```

Exact result returned to the model:

```
PreToolUse:mcp__t3-code__delegate_task hook error: [/home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/probe.sh delegate]: hook-probe blocked delegate_task
```

**Q2** Do hooks declared in a skill's `SKILL.md` frontmatter fire and block calls? **Yes.** They registered when the model invoked the skill with the Skill tool, mid-session, with no restart. The Q1 block above came from skill frontmatter too.

| Step | Skill invoked? | Call | Result |
| --- | --- | --- | --- |
| Control | No | Edit `PROTECTED.txt` | Succeeded, nothing logged |
| 5.1 | Yes | Edit `PROTECTED.txt` | Blocked |
| 5.2 | Yes | Edit `ALLOWED.txt` | Succeeded, both hooks logged |

Log lines for 5.1, then 5.2:

```json
{"mode":"edit","hook_event_name":"PreToolUse","tool_name":"Edit","tool_input_keys":["file_path","new_string","old_string","replace_all"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
{"mode":"log","hook_event_name":"PreToolUse","tool_name":"Edit","tool_input_keys":["file_path","new_string","old_string","replace_all"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
{"mode":"edit","hook_event_name":"PreToolUse","tool_name":"Edit","tool_input_keys":["file_path","new_string","old_string","replace_all"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
{"mode":"log","hook_event_name":"PreToolUse","tool_name":"Edit","tool_input_keys":["file_path","new_string","old_string","replace_all"],"permission_mode":"bypassPermissions","session_id":"a4037749-cdbc-46c2-bf16-f6ec1f63f180"}
```

Exact result returned for 5.1:

```
PreToolUse:Edit hook error: [/home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/probe.sh edit]: hook-probe blocked edit of protected file: /home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/PROTECTED.txt
```

## Which skill location worked

A real directory at `~/.claude/skills/hook-probe/`. Tried in this order, each followed by at least 15 seconds before the last attempt to invoke it:

1. Copy at `<worktree>/.claude/skills/hook-probe/`: `Unknown skill: hook-probe`, immediately and again after 15s. `<worktree>/.claude/` did not exist when the session started.
2. Symlink `~/.claude/skills/hook-probe` into the worktree (project copy removed first): `Unknown skill: hook-probe`, immediately and again after 15s.
3. Real directory copied to `~/.claude/skills/hook-probe/`: discovered and invoked on the first try after 15s.

Each was tried once, so this does not establish *why* 1 and 2 failed. It is only about hot-loading mid-session: the existing skills in `~/.claude/skills/` are symlinks and are discovered fine at session start.

## bypassPermissions

The hooks blocked under `bypassPermissions`, for both `Edit` and `delegate_task`. The mode is confirmed from the hook's own stdin (`"permission_mode":"bypassPermissions"` on every logged call), not assumed from settings.

## Surprises

These were checked in the same session, after the main experiment.

1. **The hooks fail open.** With the hooks registered, `probe.sh` was temporarily renamed so the hook command pointed at nothing. The same Edit on `PROTECTED.txt` then **succeeded**. After the script was put back, the Edit was blocked again. A wrong path or a deleted validator silently disables enforcement.
2. **An `Edit|Write|MultiEdit` matcher does not protect the file.** With the hooks active, `printf ... >> spikes/hook-probe/PROTECTED.txt` through the Bash tool was not blocked.
3. **The hooks outlive the skill's files.** After `~/.claude/skills/hook-probe/` was deleted, invoking `hook-probe` again still resolved (as already loaded) and Edits on `PROTECTED.txt` were still blocked. Uninstalling a skill does not unregister its hooks from a running session.
4. **The hooks are session-wide.** The `.*` logger saw unrelated calls made after the skill was invoked (`ToolSearch`, `mcp__t3-code__orchestrator_capabilities`, `Bash`). They are not limited to work done "as" the skill.

## Implications

- **Margaret Hamilton's dispatch check** can be a `PreToolUse` hook with matcher `mcp__t3-code__delegate_task`, declared in `margaret-hamilton/SKILL.md` frontmatter. That is where it has to go for T3, where Margaret runs as an invoked skill. This probe did not test `agents/claude/margaret-hamilton.md` frontmatter.
- **Scotty's protected-files check** can be a `PreToolUse` hook declared in `scotty/SKILL.md` frontmatter, as planned.
- **Both only load once the skill is invoked.** A session that never invokes the skill has no check. Once invoked, the check applies to the whole session, so it must be safe for unrelated calls later in the same thread.
- **The real hooks should fail closed where possible.** Given surprise 1, the hook command should be a wrapper that exits 2 if the validator is missing or errors, not a bare path to the validator.
- **The protected-files hook is a guardrail, not a boundary.** Given surprise 2, pair it with a check that doesn't depend on which tool made the change, such as a `git diff --name-only <base>` check against the protected list before push or in CI.
- No fallback is needed for Q1 or Q2, as both are Yes.

## Not tested

- A skill started by a typed `/skill` command. Only invocation through the Skill tool was tested.
- Whether the hooks survive a resumed session or context compaction.
- Whether they apply inside native subagents or `delegate_task` children.
- A missing hook script on the `delegate_task` matcher specifically. Fail-open was observed on the `Edit` matcher only.

## Re-running

The command paths in `skill/SKILL.md` are absolute paths into the worktree this was run from. Change them to your checkout first, then copy (don't symlink) `skill/` to `~/.claude/skills/hook-probe/` and invoke it. Use a throwaway session: the hooks stay registered until it ends, and they block every `delegate_task` call.
