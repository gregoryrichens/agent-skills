# Agent Skills

Personal agent skills, kept in one repo and symlinked into `~/.claude/skills/` and other model skill directories on each device.

## Skills

| Skill | What it does |
|---|---|
| [chief-of-staff](chief-of-staff/SKILL.md) | Prioritisation, decisions and weekly reviews |
| [code-reviewer](code-reviewer/SKILL.md) | Structured review of a diff or PR |

## Setup on a new device

```bash
git clone <repo-url> ~/agent-skills
mkdir -p ~/.claude/skills
for d in ~/agent-skills/*/; do
  [ -f "$d/SKILL.md" ] && ln -sfn "${d%/}" ~/.claude/skills/"$(basename "$d")"
done
```

This links each skill folder on its own, so other skills already in `~/.claude/skills/` are left alone. Run it again after adding a skill.

To update: `git -C ~/agent-skills pull`. The symlinks pick up changes straight away.

## Conventions

- The folder name must match the `name:` field in that skill's `SKILL.md` frontmatter.
- `SKILL.md` is required. It holds the frontmatter plus the core persona and workflow.
- `references/` is optional. These files are read only when `SKILL.md` points the agent to them.
- `scripts/` is optional. Deterministic helpers the skill can run. Keep them executable (`chmod +x`).
