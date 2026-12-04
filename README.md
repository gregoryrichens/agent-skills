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

`~/.agents/skills/` is the provider-neutral skills directory. Codex and Gemini CLI both read it, and Antigravity can after step 3.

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

### 3. Point Antigravity at `~/.agents/skills/` (Antigravity only)

Antigravity reads personal skills from `~/.gemini/config/skills/`, not `~/.agents/skills/`. One config file fixes that, with no extra symlinks. This creates it only if it doesn't already exist:

```bash
mkdir -p ~/.gemini/config
[ -e ~/.gemini/config/skills.json ] || cat > ~/.gemini/config/skills.json <<'JSON'
{
  "entries": [{ "path": "../../.agents/skills" }]
}
JSON
```

Antigravity doesn't expand `~`, and resolves relative paths from the config file's folder, so `../../.agents/skills` means `~/.agents/skills`. If `skills.json` already exists, add the entry to its `entries` list by hand. Run `/skills` in Antigravity to check the skills appear.

You only need this once: new skills linked into `~/.agents/skills/` show up automatically.

Steps 1 and 2 link each skill folder on its own, so other skills already in those directories are left alone. Run them again after adding a skill.

To update: `git -C ~/agent-skills pull`. The symlinks pick up changes straight away.

## Conventions

- The folder name must match the `name:` field in that skill's `SKILL.md` frontmatter.
- `SKILL.md` is required. It holds the frontmatter plus the core persona and workflow.
- `references/` is optional. These files are read only when `SKILL.md` points the agent to them.
- `scripts/` is optional. Deterministic helpers the skill can run. Keep them executable (`chmod +x`).
