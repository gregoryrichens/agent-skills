# Agent Skills

Personal agent skills, kept in one repo and symlinked into the shared `~/.agents/skills/` directory on each device, so any agent that supports it can use them.

## Skills

| Skill | What it does |
|---|---|
| [chief-of-staff](chief-of-staff/SKILL.md) | Prioritisation, decisions and weekly reviews |
| [code-reviewer](code-reviewer/SKILL.md) | Structured review of a diff or PR |

## Setup on a new device

Clone the repo anywhere you like, then move into it:

```bash
git clone <repo-url> agent-skills
cd agent-skills
```

Run steps 1, 2 and 4 from inside this folder. Each link records the folder's full path through `$PWD`, so it keeps working after you leave the folder. If you move the repo later, run the steps again.

### 1. Link into `~/.agents/skills/`

`~/.agents/skills/` is the provider-neutral skills directory. Codex and Gemini CLI both read it, and Antigravity can after step 3.

```bash
mkdir -p ~/.agents/skills
for d in */; do
  [ -f "$d/SKILL.md" ] && ln -sfn "$PWD/${d%/}" ~/.agents/skills/"$(basename "$d")"
done
```

### 2. Link into `~/.claude/skills/` (Claude Code only)

Claude Code doesn't read `~/.agents/skills/` yet, only `~/.claude/skills/`. Link the same skills there too:

```bash
mkdir -p ~/.claude/skills
for d in */; do
  [ -f "$d/SKILL.md" ] && ln -sfn "$PWD/${d%/}" ~/.claude/skills/"$(basename "$d")"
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

### 4. Link the Claude agents into `~/.claude/agents/` (Claude Code only)

`agents/claude/` holds Claude Code custom agents. `margaret-hamilton.md` loads her skill at startup and stops her editing files, which a skill can only ask. Her instructions stay in the skill.

```bash
mkdir -p ~/.claude/agents
for f in agents/claude/*.md; do
  ln -sfn "$PWD/$f" ~/.claude/agents/"$(basename "$f")"
done
```

Run `claude --agent margaret-hamilton` to start a session as her. You never start engineers yourself: she creates each one with `delegate_task`, on whichever provider suits the task.

### After adding, renaming or deleting a skill

**Re-run steps 1, 2 and 4 from inside the repo whenever you add a skill or agent.** Links are made one skill at a time, so a new skill isn't picked up until you do. Re-running is safe: existing links are replaced with identical ones, and anything else in those directories is left alone.

Re-running doesn't remove links to skills you've renamed or deleted. To clear out links that point at nothing:

```bash
find ~/.claude/skills ~/.agents/skills ~/.claude/agents -maxdepth 1 -type l ! -exec test -e {} \; -print -delete
```

To update, run `git pull` inside the repo folder. The symlinks pick up changes straight away.

## Conventions

- The folder name must match the `name:` field in that skill's `SKILL.md` frontmatter.
- `SKILL.md` is required. It holds the frontmatter plus the core persona and workflow.
- `references/` is optional. These files are read only when `SKILL.md` points the agent to them.
- `scripts/` is optional. Deterministic helpers the skill can run. Keep them executable (`chmod +x`).
- `agents/claude/<name>.md` is optional. Its `name:` must match the skill's, and its body should only point to the skill, so the instructions live in one place.
