#!/usr/bin/env bash
# Dry-run wrapper: DRY_RUN=1 confines writes to sandbox/. Usage: scripts/sandbox_run.sh <command...>
set -eu
cd "$(dirname "$0")/.."
if grep -qE '^global_pause:\s*true' config/autonomy.yaml; then echo "global_pause is true: exiting (logged)"; exit 0; fi
export DRY_RUN=1
mkdir -p sandbox
exec "$@"
