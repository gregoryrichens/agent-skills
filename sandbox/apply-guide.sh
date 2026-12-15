#!/bin/sh
# Run inside a Docker sandbox. Replaces the guide that `sbx create` writes into
# each agent CLI's instructions file with sandbox/guide.md, but only if Docker's
# text in every file matches sandbox/docker-guide.reviewed.md. Otherwise it
# changes nothing.
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
guide=$dir/guide.md
reviewed=$dir/docker-guide.reviewed.md
new=${TMPDIR:-/tmp}/docker-guide.new.md
files="$HOME/.claude/CLAUDE.md $HOME/.codex/AGENTS.md $HOME/AGENTS.md"
todo=
failed=0

# Docker's text: the guidance and kits sections, with the per-file kit notes path normalized.
docker_text() {
  awk '/<!-- sbx:(guidance|kits-section) start -->/ { on = 1 }
       on { print }
       /<!-- sbx:(guidance|kits-section) end -->/ { on = 0 }' "$1" |
    sed -E 's#[^ `(]*/kits-agent-context/#<kits-agent-context>/#g'
}

# Check every file before changing any.
for f in $files; do
  [ -f "$f" ] || continue
  if ! grep -q '<!-- sbx:guidance start -->' "$f"; then
    if grep -qE 'sbx:|kits-agent-context|sbx secret' "$f"; then
      echo "FAIL $f: Docker text found outside the known markers" >&2
      failed=1
    else
      echo "skip $f: no Docker guide"
    fi
  elif docker_text "$f" | cmp -s - "$guide"; then
    echo "ok   $f: already replaced"
  elif docker_text "$f" | cmp -s - "$reviewed"; then
    todo="$todo $f"
  else
    docker_text "$f" > "$new"
    echo "FAIL $f: Docker's guide differs from the reviewed copy. Changes:" >&2
    diff -u "$reviewed" "$new" >&2 || true
    failed=1
  fi
done

if [ "$failed" -ne 0 ]; then
  cat >&2 <<EOF

Changed nothing. Read the changes above, copy anything new that agents need into
sandbox/guide.md, then accept Docker's new text and re-run:
  cp $new $reviewed
EOF
  exit 1
fi

for f in $todo; do
  cp "$f" "$f.docker-original"
  awk -v guide="$guide" '
    /<!-- sbx:guidance start -->/ { while ((getline l < guide) > 0) print l; close(guide); skip = 1; next }
    /<!-- sbx:(guidance|kits-section) start -->/ { skip = 1; next }
    /<!-- sbx:(guidance|kits-section) end -->/ { skip = 0; next }
    !skip' "$f.docker-original" > "$f"
  echo "done $f: Docker's guide replaced (original saved as $f.docker-original)"
done
