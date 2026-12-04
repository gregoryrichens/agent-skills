# Agent Skills

Personal agent skills, kept in one repo and symlinked into the shared `~/.agents/skills/` directory on each device, so any agent that supports it can use them.

## Skills

| Skill | What it does |
|---|---|
| [chief-of-staff](chief-of-staff/SKILL.md) | Prioritisation, decisions and weekly reviews |
| [code-reviewer](code-reviewer/SKILL.md) | Structured review of a diff or PR |

## Setup on a new device

Clone the repo:

```bash
git clone <repo-url> ~/agent-skills
```

### 1. Link into `~/.agents/skills/`

`~/.agents/skills/` is the provider-neutral skills directory. Codex and Gemini CLI both read it.

```bash
mkdir -p ~/.agents/skills
for d in ~/agent-skills/*/; do
  [ -f "$d/SKILL.md" ] && ln -sfn "${d%/}" ~/.agents/skills/"$(basename "$d")"
done
```

### 2. Link into `~/.claude/skills/` (Claude Code only)

Claude Code doesn't read `~/.agents/skills/` yet, only `~/.claude/skills/`. Link the same skills there too:

```bash
mkdir -p ~/.claude/skills
for d in ~/agent-skills/*/; do
  [ -f "$d/SKILL.md" ] && ln -sfn "${d%/}" ~/.claude/skills/"$(basename "$d")"
done
```

Skip this step if you don't use Claude Code, or once Claude Code supports `~/.agents/skills/`.

Both steps link each skill folder on its own, so other skills already in those directories are left alone. Run them again after adding a skill.

To update: `git -C ~/agent-skills pull`. The symlinks pick up changes straight away.

## Conventions

- The folder name must match the `name:` field in that skill's `SKILL.md` frontmatter.
- `SKILL.md` is required. It holds the frontmatter plus the core persona and workflow.
- `references/` is optional. These files are read only when `SKILL.md` points the agent to them.
- `scripts/` is optional. Deterministic helpers the skill can run. Keep them executable (`chmod +x`).
