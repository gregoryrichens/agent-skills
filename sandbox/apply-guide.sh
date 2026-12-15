#!/bin/sh
# Run inside a Docker sandbox. Replaces the guide `sbx create` writes into each
# agent CLI's instructions file with sandbox/guide.md.
set -eu
guide=$(cd "$(dirname "$0")" && pwd)/guide.md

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
