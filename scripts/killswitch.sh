#!/usr/bin/env bash
# Usage: scripts/killswitch.sh on|off "reason". Human-invoked via /kill and /resume. Edits ONLY the global_pause line and commits that file.
set -eu
cd "$(dirname "$0")/.."
mode="${1:-}"; reason="${2:-no reason given}"
case "$mode" in on) val=true;; off) val=false;; *) echo "usage: killswitch.sh on|off \"reason\""; exit 2;; esac
f=config/autonomy.yaml
grep -qE '^global_pause:' "$f" || { echo "global_pause line not found"; exit 1; }
sed -E -i.bak "s/^global_pause:[[:space:]]*(true|false)/global_pause: $val/" "$f" && rm -f "$f.bak"
echo "global_pause is now $val"
if git rev-parse --git-dir >/dev/null 2>&1; then
  git add "$f" && git commit -q -m "chore(killswitch): global_pause=$val ($reason)" -- "$f" 2>/dev/null && echo "committed" || echo "nothing to commit"
fi
