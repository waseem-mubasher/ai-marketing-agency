---
description: "Write the daily growth standup brief (CMO + one section per department) for the 09:00 Toronto call. Read-only except the report file."
---
# /standup

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **cmo head**. Set `BOARD_ROLE=cmo` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=cmo .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. Read `scripts/board.py list`, the newest `reports/cmo-weekly-*.md`, `reports/agent-scorecard-*.md`, `reports/alerts/`, `seo/gsc-snapshots/` and `runs/` cost data (`.venv/bin/python scripts/cost_meter.py`). Quote numbers from files only; say "not measurable yet" where data is missing.
2. Write `reports/standup/<YYYY-MM-DD>.md` (DRY_RUN: under `sandbox/`) with: a 3-line CMO headline; then one short section each for SEO, GEO, Social, PMM, Partnerships, Analytics, QA: what moved yesterday, what is blocked (and on whom), what is due today, any decision needed from the owner. At most 5 decisions overall, each phrased as a yes/no or A/B choice.
3. Keep it under one page. No new claims, no estimates, no recommendations that spend money or publish.
4. The in-call Claude (Claude Meetings) reads this file to answer "status of <department>". Departments are sections of this file, not separate attendees.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh cmo "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
