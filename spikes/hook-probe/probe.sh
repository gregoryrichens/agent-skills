#!/usr/bin/env bash
# PreToolUse probe: logs every call it receives, then allows or blocks it.
# Usage: probe.sh log|edit|delegate   (hook JSON on stdin)
# Exit 0 allows the tool call. Exit 2 blocks it and stderr is returned to the model.
set -u

mode="${1:-}"
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
input="$(cat)"

jq -c --arg mode "$mode" '{
  mode: $mode,
  hook_event_name,
  tool_name,
  tool_input_keys: ((.tool_input // {}) | keys),
  permission_mode,
  session_id
}' <<<"$input" >>"$dir/log.jsonl"

case "$mode" in
  log)
    exit 0
    ;;
  edit)
    file_path="$(jq -r '.tool_input.file_path // empty' <<<"$input")"
    if [[ "$file_path" == *spikes/hook-probe/PROTECTED.txt ]]; then
      echo "hook-probe blocked edit of protected file: $file_path" >&2
      exit 2
    fi
    exit 0
    ;;
  delegate)
    echo "hook-probe blocked delegate_task" >&2
    exit 2
    ;;
  *)
    echo "usage: probe.sh log|edit|delegate" >&2
    exit 1
    ;;
esac
