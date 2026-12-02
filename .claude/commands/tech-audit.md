---
description: "Monthly technical SEO audit of joiyn.ai (1st of month); light weekly variant on request."
---
# /tech-audit

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **seo head**. Set `BOARD_ROLE=seo` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=seo .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. `tech-auditor` (first-party only): SSG output per route, canonicals, sitemap lastmod, robots vs Cloudflare data, CWV, JSON-LD validity, duplicate titles, orphan pages.
2. Findings -> tickets by severity. Only change types listed under Tier A in `config/autonomy.yaml` may ever be Tier A; everything else is Tier B.
3. Write `reports/tech-audit-<YYYY-MM>.md`.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh seo "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
