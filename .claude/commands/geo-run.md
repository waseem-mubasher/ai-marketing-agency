---
description: "GEO/AEO head run: AI-citation probe, source mapping, answer specs, entity checks (Wed 07:30)."
---
# /geo-run

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **geo head**. Set `BOARD_ROLE=geo` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=geo .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. `citation-prober` (runs `scripts/geo_probe.py`; confirm the spend cap in `config/limits.yaml` first; DRY_RUN => no API calls). Report visibility % as "Claude's view only"; never rank positions; prompts with <60 logged runs are low-confidence.
2. `source-mapper` -> tickets: answer pages (to SEO via hand-off), off-page targets (SEO), thread targets (Partnerships).
3. `answer-spec-writer` -> specs handed to SEO `brief-writer` as hand-off tickets.
4. `entity-schema-auditor` and `crawler-guard` -> findings as tickets/alerts in `reports/alerts/`.
5. If a probe shows an AI engine stating something false about Joiyn: ticket for PMM `product-knowledge-steward` (facts fix), and tell the CMO.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh geo "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
