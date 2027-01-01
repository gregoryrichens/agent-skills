#!/bin/sh
# Run inside a Docker sandbox. It:
# 1. replaces the guide `sbx create` writes into each agent CLI's instructions
#    file with sandbox/guide.md;
# 2. puts sandbox/global-rules.md into each agent's global instructions file,
#    between start and end markers, and rewrites only that block on later runs;
# 3. installs a git post-merge hook that runs this script after a merge while
#    main is checked out, so merged rules reach the files.
# Nothing is changed until the inputs and every destination's markers check out.
# A file is only ever replaced in one step, after its backup exists, so a
# failure leaves it as it was, the hook is not installed, and the script exits
# non-zero.
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
guide=$dir/guide.md
rules=$dir/global-rules.md
start='<!-- agent-skills:global-rules start -->'
end='<!-- agent-skills:global-rules end -->'
hook_id='# agent-skills:apply-guide'
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

# Read both files once, so that one that can't be read stops the script before
# anything changes. awk takes their text from the environment.
GUIDE_TEXT=$(cat "$guide" 2> /dev/null) || GUIDE_TEXT=
RULES_TEXT=$(cat "$rules" 2> /dev/null) || RULES_TEXT=
export GUIDE_TEXT RULES_TEXT
if [ -z "$GUIDE_TEXT" ] || [ -z "$RULES_TEXT" ]; then
  echo "stopped: $guide or $rules is missing, empty or unreadable, so nothing was changed." >&2
  exit 1
fi

# Succeeds if file $1 is missing or its markers are in order: none, or one
# start followed by one end.
markers_ok() {
  [ ! -e "$1" ] || awk -v s="$start" -v e="$end" '
    $0 == s { seq = seq "s" }
    $0 == e { seq = seq "e" }
    END { exit seq != "" && seq != "se" }' "$1"
}

set -- "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md" "$HOME/AGENTS.md" "$HOME/.gemini/AGENTS.md"
for f in "$@"; do
  markers_ok "$f" || {
    echo "stopped: $f can't be read, or its global rules markers are unbalanced or out of order. Fix it by hand. Nothing was changed." >&2
    exit 1
  }
done

# Stop before changing anything if the clone already has a post-merge hook of
# someone else's: this script never overwrites it.
hook=
if ! hooks=$(git -C "$dir" rev-parse --path-format=absolute --git-path hooks 2> /dev/null); then
  echo "post-merge hook not changed: $dir is not in a git clone"
elif [ -n "$(git -C "$dir" config --get core.hooksPath)" ]; then
  echo "post-merge hook not installed: core.hooksPath is set, so a hook there would run for other clones"
else
  hook=$hooks/post-merge
  # -L catches a dangling symlink, which -e does not.
  if { [ -e "$hook" ] || [ -L "$hook" ]; } && ! grep -qsF "$hook_id" "$hook"; then
    echo "stopped: $hook already exists and was not installed by this script." >&2
    echo "Move it aside, then run this script again." >&2
    exit 1
  fi
fi

# Copies file $1 to $2 unless $2 exists. The copy appears in one step, so an
# interrupted copy is never mistaken for a backup.
backup_once() {
  [ ! -e "$2" ] || return 0
  if cp -p "$1" "$2.new" && mv "$2.new" "$2"; then
    return 0
  fi
  rm -f "$2.new"
  return 1
}

# Replaces file $1 with the contents of file $2. The new content is written to
# a copy beside $1, which then takes its place in one step.
replace_file() {
  target=$1
  if [ -L "$target" ]; then
    target=$(readlink -f "$target") || return 1
  fi
  new=$(mktemp "$target.XXXXXX") || return 1
  if [ -e "$target" ]; then
    cp -p "$target" "$new" || {
      rm -f "$new"
      return 1
    }
  fi
  if cat "$2" > "$new" && mv "$new" "$target"; then
    return 0
  fi
  rm -f "$new"
  return 1
}

# Replaces the guide `sbx create` wrote into file $1, if it wrote one.
replace_guide() {
  f=$1
  grep -qs '<!-- sbx:guidance start -->' "$f" || return 0
  backup_once "$f" "$f.docker-original" || return 1
  awk '
    /<!-- sbx:guidance start -->/ { print ENVIRON["GUIDE_TEXT"]; skip = 1; next }
    /<!-- sbx:(guidance|kits-section) start -->/ { skip = 1; next }
    /<!-- sbx:(guidance|kits-section) end -->/ { skip = 0; next }
    !skip' "$f" > "$tmp" || return 1
  replace_file "$f" "$tmp" || return 1
  echo "replaced Docker's guide in $f"
}

# Puts the rules block into file $1. If the file already has the block, only
# the block is replaced. Otherwise a hand-written "# Global rules" section
# (up to the next level-one heading) is replaced, or the block is appended.
apply_rules() {
  f=$1
  if [ ! -d "$(dirname "$f")" ]; then
    echo "skipped $f: its folder does not exist"
    return 0
  fi
  if [ -e "$f" ] && grep -qxF "$start" "$f"; then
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
  awk -v mode="$mode" -v start="$start" -v end="$end" '
    BEGIN { block = start "\n" ENVIRON["RULES_TEXT"] "\n" end "\n" }
    mode == "block" && $0 == start { printf "%s", block; skip = 1; next }
    mode == "block" && $0 == end { skip = 0; next }
    mode == "section" && !done && $0 == "# Global rules" { printf "%s", block; skip = 1; done = 1; next }
    mode == "section" && skip && /^# / { skip = 0; print ""; print; next }
    skip { next }
    { print }
    END { if (mode == "append") { if (NR > 0) print ""; printf "%s", block } }
  ' "$src" > "$tmp" || return 1
  if [ -e "$f" ] && cmp -s "$tmp" "$f"; then
    echo "global rules already current in $f"
    return 0
  fi
  if [ -e "$f" ]; then
    backup_once "$f" "$f.pre-global-rules" || return 1
  fi
  replace_file "$f" "$tmp" || return 1
  echo "$what"
}

status=0
for f in "$1" "$2" "$3"; do
  replace_guide "$f" || {
    echo "failed to replace Docker's guide in $f, which was left as it was" >&2
    status=1
  }
done
for f in "$@"; do
  apply_rules "$f" || {
    echo "failed to update the global rules in $f, which was left as it was" >&2
    status=1
  }
done

if [ "$status" = 0 ] && [ -n "$hook" ]; then
  mkdir -p "$hooks"
  cat > "$hook.tmp" << 'HOOK'
#!/bin/sh
# agent-skills:apply-guide
if [ "$(git symbolic-ref --short -q HEAD)" = main ]; then
  sh sandbox/apply-guide.sh
fi
HOOK
  chmod +x "$hook.tmp"
  mv "$hook.tmp" "$hook"
  echo "installed the post-merge hook in $hook"
fi
exit "$status"
