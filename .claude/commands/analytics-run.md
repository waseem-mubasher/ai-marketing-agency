---
description: "Analytics & Ops head run: data pulls, anomalies, snapshots, cost check (daily 06:00 light, Fri 14:00 full)."
---
# /analytics-run

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **analytics head**. Set `BOARD_ROLE=analytics` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=analytics .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. Unless DRY_RUN: run the available `scripts/pull_*.py` (GSC, Ahrefs, Cloudflare). Missing connector => note "not connected yet", do not guess numbers.
2. `perf-reporter` -> `seo/gsc-snapshots/<date>.md`; 7/28/90-day page checkpoints.
3. `anomaly-watch` -> `reports/alerts/<date>.md` for deindexing, traffic drops, blocked crawlers, failed builds. Alerts go to the owning head, not the CMO.
4. `automation-operator`: `scripts/cost_meter.py`; exit 1 = escalate (>=80%), exit 2 = pause that role.
5. Friday full run also feeds `/weekly-report`.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh analytics "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
