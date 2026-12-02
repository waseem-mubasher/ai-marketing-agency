---
description: "CMO weekly plan: read scorecards and board, set priorities, create work orders within WIP limits (Mon 06:30)."
---
# /cmo-weekly-plan

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **cmo head**. Set `BOARD_ROLE=cmo` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=cmo .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. Read last `reports/cmo-weekly-*.md` and `reports/agent-scorecard-*.md` (newest), `scripts/board.py list`, and open decisions.
2. Run `.venv/bin/python scripts/cost_meter.py`; if any role is paused (exit 2), do not assign it work.
3. Choose this week's priorities (<= 5). Respect `max_new_pages_per_week` (Phase 1: 2), 5 scripts/batch, 3 open growth PRs.
4. Create tickets with `BOARD_ROLE=cmo .venv/bin/python scripts/board.py new --dept <d> --type <t> --owner <agent> ...`. Cross-department requests use `type: handoff` with objective, inputs, acceptance criteria, due date, risk level and required human action in the body.
5. Resolve rejected hand-offs (CMO arbitrates; this breaks agent loops). Escalate to the owner: legal/comparative claims, anything needing login/payment/public posting, spend over 80% of a ceiling, any AI answer stating something false about Joiyn (route to PMM facts, not more content).
6. Write `calendar/<YYYY>-W<WW>.md` (priorities, owners, due dates, human actions needed). You do not write content.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh cmo "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
