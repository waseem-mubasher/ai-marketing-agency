---
description: "Weekly Agent Scorecard: which agent hallucinated, over-edited or underperformed, with the model actually served (Fri 16:00)."
---
# /friday-audit

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **qa head**. Set `BOARD_ROLE=qa` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=qa .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. `agent-auditor` computes the design notes metrics per agent from `runs/**/*.jsonl`, board histories, QA verdicts and PR diffs. Flag `model_served != config/models.yaml`.
2. Write `reports/agent-scorecard-<YYYY-WW>.md`: grades A-D; the 3 worst outputs with evidence and a proposed fix (a PR to this repo; agents never merge changes to their own definitions, `config/` or `models.yaml`).
3. Grade D or any fabrication => list the agent as PAUSED (the owner lifts it). Two weeks below B => propose tier demotion. Include the latest red-team catch rate.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh qa "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
