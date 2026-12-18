# Hooks

Rules that a hook enforces, so they don't depend on the agent remembering them. One section per agent.

The hook behaviour these sections rely on was verified by a live test on 2026-12-15: T3's tool reaches Claude Code hooks as `mcp__t3-code__delegate_task` with the handoff in `tool_input.task`, hooks in a skill's frontmatter fire, and exit code 2 blocks the call. The evidence is in closed PR [#8](https://github.com/gregoryrichens/agent-skills/pull/8).

## Margaret Hamilton

Both hooks are declared in the `hooks.PreToolUse` frontmatter of [`margaret-hamilton/SKILL.md`](../margaret-hamilton/SKILL.md). Claude Code registers them when the skill is invoked. They live in the skill because in T3 she runs as a skill invoked in a thread, where [`claude/margaret-hamilton.md`](claude/margaret-hamilton.md) doesn't load.

A call is blocked by exiting with code 2, and the agent sees what the hook wrote to stderr. Any other non-zero exit lets the call through, so both hooks are written to end in 2 whenever something goes wrong.

### Dispatch guard

**Enforces:** every `delegate_task` call carries a handoff that passes `validate-handoff`. It also blocks the call if the guard or the validator is missing or not executable, `jq` is missing, the hook input isn't JSON, or `task` is missing or empty.

**Declared:** matcher `mcp__t3-code__delegate_task`, running [`margaret-hamilton/scripts/dispatch-guard`](../margaret-hamilton/scripts/dispatch-guard). The command finds the script through `${CLAUDE_PLUGIN_ROOT}`, which Claude Code sets to the skill's own folder for hooks declared in a skill. The command checks that the guard exists before running it, because a hook pointing at a missing script doesn't block.

**Does not cover:**

- Other ways to start or instruct an agent: a native subagent tool, T3's `t3_thread_launch`, `create_threads` or `t3_thread_send`, or a CLI run through Bash. A `delegate_task` served under any other MCP server name is missed too.
- Anything but the handoff's format. It doesn't check that the human approved the plan, that `target` matches the handoff's model and effort, that the task starts with `Use the scotty skill.`, or any rule marked "judgment" in `handoff-kinds.md`.
- A hook that the harness cancels or times out before it exits.
- Sessions that never load the skill. There is no check until the skill is invoked.
- Once the skill loads, the hook applies for the rest of the session, including to `delegate_task` calls that have nothing to do with Margaret.
- Behaviour in subagents and after compaction is untested.

**Porting:** reuse the script as it is and write only the config. Codex CLI and Antigravity have a `PreToolUse` hook and Gemini CLI has `BeforeTool`; each can block a call. In the config, set the matcher to that harness's name for `delegate_task`, use that harness's way of locating the script, and keep the existence check. The script needs stdin to be JSON with the handoff at `tool_input.task`; if a harness puts it elsewhere, map it in the config's command.

### No file edits

**Enforces:** Margaret doesn't edit files with the editing tools. Every matching call is blocked with `Margaret Hamilton does not edit files. Engineers own all changes; use scripts/tracker for the tracker.`

**Declared:** matcher `Write|Edit|MultiEdit|NotebookEdit`, with the command inline in the frontmatter. There is no script to go missing.

**Does not cover:**

- Bash can still write files (`>`, `sed -i`, `git apply` and so on), as can any other tool that isn't in the matcher. This is a guardrail, not a security boundary.
- It can't tell who is editing. Once the skill loads, the hook applies for the rest of the session, so edits are blocked even after you move on to other work in that thread. Start a new session to edit.
- Sessions that never load the skill. `claude --agent margaret-hamilton` also has its own block, from `disallowedTools` in the agent wrapper.
- Behaviour in subagents and after compaction is untested.

**Porting:** the same inline command works on any harness with a blocking pre-tool hook (`PreToolUse` in Codex CLI and Antigravity, `BeforeTool` in Gemini CLI). Only the config differs: set the matcher to that harness's names for its file-editing tools.
