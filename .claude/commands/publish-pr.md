---
description: "Open a growth/* PR to <site-repo> for a READY ticket (publisher only). Never touches main."
---
# /publish-pr

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **analytics head**. Set `BOARD_ROLE=analytics` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=analytics .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
1. Pick tickets in `board/ready/`. Run `BOARD_ROLE=analytics .venv/bin/python scripts/board.py validate <ID>`; stop on any failure.
2. Respect `max_open_growth_prs` (3). Tier must be B unless `config/autonomy.yaml` lists the change type under Tier A `enabled_change_types` (starts empty).
3. Call `publisher`: branch `growth/<ticket-id>-<slug>` in the <site-repo> checkout, content files only (answers/compare/blog/content/docs-content, llms*.txt, sitemap.xml, public/blog). Anything else is Tier C and the CI guard will reject it.
4. **Registration:** a brand-new route also needs one entry each in `src/App.tsx` and the SSG list in `vite.config.ts`. Those files are outside the growth allowlist. The PR body gets a `## registration` section listing the exact two lines for the owner to add in a separate human commit. (Resolved properly by the design notes.)
5. PR body sections (all required): `## ticket`, `## qa-verdict` (must say pass), `## claims-checked`, `## persuasion-verdict`, `## tier`, `## models-served`, `## routes` (public routes, one per `- /path` line), `## registration`.
6. Run `npm run build` in the <site-repo> checkout and confirm the prerendered pages exist before opening. DRY_RUN or global_pause: write the PR body to `sandbox/` and open nothing.
7. Move the ticket to `pr-open`. Tier B: the owner merges (target <= 48h). After merge: `merged` -> `indexing` (`index-monitor`) -> `monitoring` (+7/+28/+90 days) -> `done`.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh analytics "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
