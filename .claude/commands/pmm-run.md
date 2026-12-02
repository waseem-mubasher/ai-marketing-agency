---
description: "Product Marketing head run: messaging, competitor and VoC updates, facts-file drift, persuasion reviews (Mon 07:30)."
---
# /pmm-run

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **pmm head**. Set `BOARD_ROLE=pmm` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=pmm .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. `product-knowledge-steward`: report drift/conflicts in `knowledge/product-facts.yaml` vs live site; propose changes for the owner (never mark an item verified yourself).
2. `competitive-intel`: refresh competitor facts (own public pages only, URL + retrieved_at). Facts older than 30 days => compare-page refresh ticket and page marked unverified.
3. `voc-researcher`: update the pain/quote bank (quotes <= 15 words with link).
4. `positioning-strategist` / `web-copywriter` only for tickets assigned to PMM.
5. Persuasion reviews: for each queued item call `persuasion-reviewer`, then record `BOARD_ROLE=pmm .venv/bin/python scripts/board.py persuasion <ID> pass|revise`. The reviewer cannot override QA.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh pmm "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
