---
description: "SEO head run: research, brief, draft, edit stages for tickets in SEO queues (Mon/Tue/Thu 08:30)."
---
# /seo-run

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **seo head**. Set `BOARD_ROLE=seo` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=seo .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. List SEO tickets (`scripts/board.py list`). Pick up `inbox/research/brief/draft/edit` ones up to WIP limits.
2. Data first: unless DRY_RUN, run `scripts/pull_gsc.py` / `scripts/pull_ahrefs.py` (Session 3 connectors; skip with a note if absent). Agents read the resulting files.
3. Per ticket, call agents in order, one at a time, passing only what each needs: `kw-researcher` -> `brief-writer` -> `seo-writer` (brief + knowledge only, no browsing) -> `onpage-optimizer`. Save each stage's artifact into the ticket body, append history, move the ticket.
4. Run the deterministic checks on the draft (`bash scripts/check_all.sh`, plus `.venv/bin/python scripts/check_onpage.py <file>`). Fix by re-calling the writer, not by editing facts yourself.
5. Hand off to persuasion review (`/pmm-run` queue) for CTA/headline/hook blocks, then to QA (`/qa-gate`). Max 2 QA loop-backs.
6. Off-page: when the owner-approved batch exists, `/listing-batch` runs it. Never start submissions yourself.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh seo "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
