#!/usr/bin/env bash
# Checks that CHANGELOG.md has an entry for the given version.
# Usage: check-changelog.sh <version> [changelog-path]
set -euo pipefail

version="${1:-}"
changelog="${2:-CHANGELOG.md}"

if [[ -z "$version" ]]; then
  echo "Usage: $0 <version> [changelog-path]" >&2
  exit 2
fi

if [[ ! -f "$changelog" ]]; then
  echo "FAIL: $changelog not found" >&2
  exit 1
fi

# Strip a leading "v" so both v1.2.3 and 1.2.3 work.
v="${version#v}"

if grep -Eq "^##[[:space:]]+\[?v?${v//./\\.}\]?([[:space:]]|$)" "$changelog"; then
  echo "OK: found entry for $v in $changelog"
else
  echo "FAIL: no '## $v' heading in $changelog" >&2
  exit 1
fi
