#!/bin/sh
# Run inside a Docker sandbox, from the clone's main worktree on main. It:
# 1. replaces the guide `sbx create` writes into each agent CLI's instructions
#    file with sandbox/guide.md;
# 2. puts sandbox/global-rules.md into each agent's global instructions file,
#    between start and end markers, and rewrites only that block on later runs;
# 3. installs a git post-merge hook that runs this script after every pull in
#    the clone's main worktree on main, so merged rules reach the files.
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
guide=$dir/guide.md
rules=$dir/global-rules.md
start='<!-- agent-skills:global-rules start -->'
end='<!-- agent-skills:global-rules end -->'
hook_id='# agent-skills:apply-guide'
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

# Stop before changing anything if the clone already has a post-merge hook of
# someone else's: this script never overwrites it.
hook=
if hooks=$(git -C "$dir" rev-parse --path-format=absolute --git-path hooks 2> /dev/null); then
  hook=$hooks/post-merge
  if [ -e "$hook" ] && ! grep -qsF "$hook_id" "$hook"; then
    echo "stopped: $hook already exists and was not installed by this script." >&2
    echo "Move it aside or add a call to $dir/apply-guide.sh to it, then run this script again." >&2
    exit 1
  fi
else
  echo "skipped the post-merge hook: $dir is not in a git clone"
fi

for f in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md" "$HOME/AGENTS.md"; do
  grep -qs '<!-- sbx:guidance start -->' "$f" || continue
  [ -e "$f.docker-original" ] || cp "$f" "$f.docker-original"
  awk -v guide="$guide" '
    /<!-- sbx:guidance start -->/ { while ((getline l < guide) > 0) print l; close(guide); skip = 1; next }
    /<!-- sbx:(guidance|kits-section) start -->/ { skip = 1; next }
    /<!-- sbx:(guidance|kits-section) end -->/ { skip = 0; next }
    !skip' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  echo "replaced Docker's guide in $f"
done

# Puts the rules block into file $1. If the file already has the block, only
# the block is replaced. Otherwise a hand-written "# Global rules" section
# (up to the next level-one heading) is replaced, or the block is appended.
apply_rules() {
  f=$1
  if [ ! -d "$(dirname "$f")" ]; then
    echo "skipped $f: its folder does not exist"
    return 0
  fi
  starts=0
  ends=0
  if [ -e "$f" ]; then
    starts=$(grep -cxF "$start" "$f" || true)
    ends=$(grep -cxF "$end" "$f" || true)
  fi
  if [ "$starts" != "$ends" ] || [ "$starts" -gt 1 ]; then
    echo "skipped $f: its global rules markers are unbalanced, fix them by hand" >&2
    return 1
  fi
  if [ "$starts" = 1 ]; then
    mode=block
    what="updated the global rules in $f"
  elif [ -e "$f" ] && grep -qx '# Global rules' "$f"; then
    mode=section
    what="replaced the hand-written '# Global rules' section in $f (backup: $f.pre-global-rules)"
  else
    mode=append
    what="added the global rules to $f"
  fi
  if [ -e "$f" ]; then src=$f; else src=/dev/null; fi
  awk -v mode="$mode" -v rules="$rules" -v start="$start" -v end="$end" '
    BEGIN {
      while ((getline l < rules) > 0) body = body l "\n"
      block = start "\n" body end "\n"
    }
    mode == "block" && $0 == start { printf "%s", block; skip = 1; next }
    mode == "block" && $0 == end { skip = 0; next }
    mode == "section" && !done && $0 == "# Global rules" { printf "%s", block; skip = 1; done = 1; next }
    mode == "section" && skip && /^# / { skip = 0; print ""; print; next }
    skip { next }
    { print }
    END { if (mode == "append") { if (NR > 0) print ""; printf "%s", block } }
  ' "$src" > "$tmp"
  if [ -e "$f" ] && cmp -s "$tmp" "$f"; then
    echo "global rules already current in $f"
    return 0
  fi
  if [ -e "$f" ] && [ ! -e "$f.pre-global-rules" ]; then
    cp "$f" "$f.pre-global-rules"
  fi
  cat "$tmp" > "$f"
  echo "$what"
}

status=0
for f in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md" "$HOME/AGENTS.md" "$HOME/.gemini/AGENTS.md"; do
  apply_rules "$f" || status=1
done

if [ -n "$hook" ]; then
  mkdir -p "$hooks"
  cat > "$hook.tmp" << 'HOOK'
#!/bin/sh
# agent-skills:apply-guide
# Installed by sandbox/apply-guide.sh. Reapplies the sandbox guide and the
# global rules after a merge in the clone's main worktree on main. A merge in
# a linked worktree or on another branch is ignored, so unmerged rules never
# reach the global files.
git_dir=$(cd "$(git rev-parse --git-dir)" && pwd -P) || exit 0
common_dir=$(cd "$(git rev-parse --git-common-dir)" && pwd -P) || exit 0
[ "$git_dir" = "$common_dir" ] || exit 0
[ "$(git symbolic-ref --short -q HEAD || true)" = main ] || exit 0
top=$(git rev-parse --show-toplevel) || exit 0
sh "$top/sandbox/apply-guide.sh" || echo "apply-guide.sh failed after the merge" >&2
exit 0
HOOK
  chmod +x "$hook.tmp"
  mv "$hook.tmp" "$hook"
  echo "installed the post-merge hook in $hook"
fi
exit "$status"
