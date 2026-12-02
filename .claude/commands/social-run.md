---
description: "Social & Video head run: scripts, persuasion review, repurposing, calendar (Thu 07:30)."
---
# /social-run

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **social head**. Set `BOARD_ROLE=social` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=social .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. `video-script-writer`: up to 5 scripts for next week (pain-first, `knowledge/voice.md`; no fabricated stats).
2. Persuasion review for every script (hand to `/pmm-run`; `persuasion-reviewer` verdict required before `ready`).
3. `repurposer` per approved script: LinkedIn (no hashtags), X, TikTok, Reels, Shorts, Facebook, captions, first comment, UTM link, upload checklist.
4. Write `content/scripts/<date>-<slug>.md` with the record sheet (teleprompter, shot notes, on-screen text, delivery/audio self-check, persuasion verdict). **the owner records and posts. Nothing is posted by any agent.**
5. Phase 2: `video-analyst` only on files the owner dropped in `content/recordings/<id>/`.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh social "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
