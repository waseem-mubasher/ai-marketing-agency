#!/usr/bin/env bash
# Runs every deterministic content/config check. Exit non-zero if any fails.
set -u
cd "$(dirname "$0")/.."
PY=${PYTHON:-$( [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3 )}
rc=0
for s in check_denylist check_darkpatterns check_vocabulary check_onpage check_jsonld check_links check_claims_coverage; do
  $PY scripts/$s.py || rc=1
done
$PY scripts/check_claims_coverage.py --stale >/dev/null 2>&1 || echo "WARN competitor facts stale (needs refresh ticket)"
$PY scripts/check_agents.py || rc=1
$PY scripts/sync_agent_models.py --check || rc=1
bash scripts/check_secrets.sh || rc=1
[ $rc -eq 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit $rc
