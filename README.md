# Agent Skills

Personal agent skills, kept in one repo and symlinked into the shared `~/.agents/skills/` directory on each device, so any agent that supports it can use them.

## Skills

| Skill | What it does |
| --- | --- |
| [chief-of-staff](chief-of-staff/SKILL.md) | Acts as a chief of staff, helping prioritise work, make decisions and run weekly reviews |
| [code-reviewer](code-reviewer/SKILL.md) | Reviews code changes for correctness, security, readability and tests |
| [dieter-rams](dieter-rams/SKILL.md) | Design agent that advises on design, writes or edits the application's design guide, produces mockups in OpenDesign, reviews designs and running UI against the guide and approved design, and audits the running UI over time |
| [margaret-hamilton](margaret-hamilton/SKILL.md) | Engineering lead that breaks down complex engineering tasks and delegates them to engineer agents |
| [scotty](scotty/SKILL.md) | You are the frontline engineer that writes code to the specifications that you are given. |
| [wernher-von-braun](wernher-von-braun/SKILL.md) | Main architect |

## Setup

Set up inside the sandbox your agents run in (recommended), or on your computer (not recommended: agents there can read everything your user account can, including credentials).

**In a sandbox:** open a shell inside the sandbox, clone the repo into the sandbox's home folder, and run the steps below there. If the sandbox tool copies skills into the agent's skills folder, turn that off when you create the sandbox, or step 2 fails on a read-only folder (Docker Sandboxes: `sbx create --skills off`, which stops the copying; your skills still load through the steps below). To update, run `git pull` in that clone, so only merged changes reach your agents.

**On your computer:** clone the repo anywhere and run the steps below.

```bash
git clone <repo-url> agent-skills
cd agent-skills
```

Run steps 1, 2, 4 and 5 from inside this folder. Each link records the folder's full path through `$PWD`, so it keeps working after you leave the folder. If you move the repo later, run the steps again. Skills import shared code from `lib/`, so install them by symlink from a clone; copying a single skill folder elsewhere won't work.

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

`agents/claude/` holds Claude Code custom agents. `margaret-hamilton.md` is for `claude --agent`: it loads her skill at startup and blocks her file-editing tools, which her skill's own hooks also do in any Claude Code session that loads the skill. Her instructions stay in the skill.

```bash
mkdir -p ~/.claude/agents
for f in agents/claude/*.md; do
  ln -sfn "$PWD/$f" ~/.claude/agents/"$(basename "$f")"
done
```

Run `claude --agent margaret-hamilton` to start a session as her. You never start engineers yourself: she creates each one with `delegate_task`, on whichever provider suits the task.

### 5. Set up the sandbox guide and global rules (Docker Sandboxes only)

`sbx create` writes Docker's stock guide into `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/AGENTS.md`, so every agent reads it on every run. It assumes Docker's default setup, which conflicts with this one: it tells agents to have you store your personal GitHub token (`sbx secret set github -t "$(gh auth token)"`), and that pushing from the sandbox is pre-authorized. See [Docker Sandboxes](https://docs.docker.com/ai/sandboxes/).

`sandbox/apply-guide.sh` fixes that and keeps your global rules current. It does three things:

1. Replaces Docker's guide with `sandbox/guide.md`, which keeps only what is true for this setup.
2. Writes `sandbox/global-rules.md` into `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/AGENTS.md` and `~/.gemini/AGENTS.md` (the global file [Antigravity reads](https://antigravity.google/docs/rules/?tab=cli)), between `<!-- agent-skills:global-rules start -->` and `<!-- agent-skills:global-rules end -->`. Later runs rewrite only what sits between the markers: anything outside them, including text a tool adds to the file itself, is kept, and edits made inside them are overwritten. The first run replaces a hand-written `# Global rules` section (up to the next level-one heading), saves the original file as `<file>.pre-global-rules`, and says what it replaced. It skips a file whose folder doesn't exist.
3. Installs a git `post-merge` hook in the clone, so each `git pull` there reruns the script. It never overwrites a `post-merge` hook that isn't its own (a dangling symlink counts as another's): it stops with a message before changing anything, and you move the other hook aside first. If `core.hooksPath` is set, it installs no hook and says so, because a hook there would also run for other clones.

Before it changes anything, the script checks that `sandbox/guide.md` and `sandbox/global-rules.md` can be read and aren't empty, and that every file it will write has its markers in order (none, or one start followed by one end). If any check fails, it changes nothing and exits non-zero. It replaces each file in one step after saving its backup, so a failure later leaves that file as it was. It installs the hook only when every step succeeded.

In an existing sandbox, pull this change, then run the script once by hand from the clone's main worktree with `main` checked out. Run it again after every `sbx create`:

```bash
sandbox/apply-guide.sh
```

Limits:

- The hook runs only after a merge or pull in the clone's main worktree while `main` is checked out. A merge in an engineer's worktree or on another branch does nothing. The hook also skips, and prints why, when `HEAD` isn't contained in the upstream of `main` (for example after a local merge of a branch, or when `main` has no upstream), or when it can't read `sandbox/` from `HEAD`. It runs the script, guide and rules as they are in `HEAD`, not your working files, so only merged content reaches your global files. A pull that rebases local commits doesn't trigger it: run the script by hand.
- It updates only the clone where you ran the script, and only inside a sandbox. It does not touch the files on your computer.
- The hook runs the script that was just merged, so whatever lands on `main` in `sandbox/` runs on the next pull. Review changes there before you merge them. Because it runs a copy, it doesn't reinstall itself: after a change to the hook's text, run the script by hand.
- Agents read the global files when they start, so a running agent keeps the rules it began with.

### After adding, renaming or deleting a skill

**Re-run steps 1, 2 and 4 from inside the repo whenever you add a skill or agent.** Links are made one skill at a time, so a new skill isn't picked up until you do. Re-running is safe: existing links are replaced with identical ones, and anything else in those directories is left alone.

Re-running doesn't remove links to skills you've renamed or deleted. To clear out links that point at nothing:

```bash
find ~/.claude/skills ~/.agents/skills ~/.claude/agents -maxdepth 1 -type l ! -exec test -e {} \; -print -delete
```

To update, run `git pull` inside the repo folder. The symlinks pick up changes straight away.

### 6. Open the engineering standards from an installed skill

The skills link to `references/engineering-standards.md` in this repo. An installed skill is a symlink, so a relative link from the skill's own folder can point at the wrong place. From an installed skill, open the file with this command, replacing `<this skill's base directory>` with the folder the skill loaded from:

```bash
cat "$(dirname "$(readlink -f "<this skill's base directory>")")/references/engineering-standards.md"
```

## Checks

Run these inside the sandbox. They need `pre-commit`.

```bash
make lint  # Markdown, links, copied paragraphs, word limits, shell and Python
make test  # unit tests in tests/, if there are any
```

Vale and lychee need Docker. Tool versions are pinned in `.pre-commit-config.yaml`.

## Conventions

- The folder name must match the `name:` field in that skill's `SKILL.md` frontmatter.
- `SKILL.md` is required. It holds the frontmatter plus the core persona and workflow.
- `references/` is optional. These files are read only when `SKILL.md` points the agent to them.
- `scripts/` is optional. Deterministic helpers the skill can run. Keep them executable (`chmod +x`).
- `agents/claude/<name>.md` is optional. Its `name:` must match the skill's, and its body should only point to the skill, so the instructions live in one place.
