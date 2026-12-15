---
name: hook-probe
description: Test skill that registers PreToolUse probe hooks. Invoke only when asked to run the hook-probe experiment.
hooks:
  PreToolUse:
    - matcher: ".*"
      hooks:
        - type: command
          command: "/home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/probe.sh log"
    - matcher: "Edit|Write|MultiEdit"
      hooks:
        - type: command
          command: "/home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/probe.sh edit"
    - matcher: "mcp__t3-code__delegate_task"
      hooks:
        - type: command
          command: "/home/agent/.t3/worktrees/agent-skills/t3-3d521b44-0dc5babb519a08ca/spikes/hook-probe/probe.sh delegate"
---

This is a test skill.
