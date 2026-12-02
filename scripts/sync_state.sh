#!/usr/bin/env bash
# Commit and push ONLY run-state paths to main (decision 2026-12-02: heads push run state directly to main of ai-marketing-agency).
# Usage: scripts/sync_state.sh <role> ["message"]. Refuses to push anything outside the allowlist: config/, .claude/, scripts/,
# fixtures/, most of knowledge/ (deny-lists, product facts, claims register) are NEVER pushed by this script.
set -u
cd "$(dirname "$0")/.."
role="${1:?usage: sync_state.sh <role> [message]}"; msg="${2:-run state}"
ALLOW=(board content calendar offpage geo seo analytics reports runs knowledge/competitors)
if [ "${DRY_RUN:-}" = "1" ]; then echo "DRY_RUN: sync_state skipped (nothing committed or pushed)"; exit 0; fi
if grep -qE '^global_pause:\s*true' config/autonomy.yaml; then echo "global_pause is true: sync skipped"; exit 0; fi
git pull -q --rebase --autostash origin main 2>/dev/null || true
for p in "${ALLOW[@]}"; do [ -e "$p" ] && git add -A -- "$p"; done
bad=$(git diff --cached --name-only | grep -vE '^(board|content|calendar|offpage|geo|seo|analytics|reports|runs)/|^knowledge/competitors/' || true)
if [ -n "$bad" ]; then echo "REFUSED: staged paths outside the allowlist:"; echo "$bad" | sed 's/^/  - /'; git reset -q; exit 1; fi
if git diff --cached --quiet; then echo "nothing to sync"; exit 0; fi
git commit -q -m "chore($role): $msg" || exit 1
for i in 1 2 3; do
  if git push -q origin HEAD:main 2>/dev/null; then echo "synced ($role)"; exit 0; fi
  git pull -q --rebase --autostash origin main || { echo "rebase conflict: stopping, needs a human"; git rebase --abort 2>/dev/null; exit 1; }
done
echo "push failed after 3 attempts"; exit 1
