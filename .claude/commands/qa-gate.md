---
description: "QA gate: fresh-context fact-check, claims/ethics review, deterministic scripts, verdict file. QA can block, never edit or publish."
---
# /qa-gate

## Step 0 (always, before anything else)
1. Read `config/autonomy.yaml`. If `global_pause: true`, print "global_pause is true: exiting", log it, and STOP. Do nothing else.
2. Read `config/limits.yaml`. Respect every limit; never exceed WIP limits (`scripts/board.py` also enforces them).
3. If env `DRY_RUN=1`: write only under `sandbox/`, open no PRs, take no Chrome actions, create no Gmail drafts, run no `scripts/pull_*` against live services. Say "DRY RUN" at the top of your output.
4. You are the **qa head**. Set `BOARD_ROLE=qa` on every `scripts/board.py` call. Only you write ticket files; role agents return JSON to you. After each agent call, append a history entry: `BOARD_ROLE=qa .venv/bin/python scripts/board.py history <ID> --agent <id> --model <model that actually served> --action <what> --notes ... --sources ... --cost ...`. Read the served model from the agent's result/transcript, not from config.
5. Follow `CLAUDE.md` hard rules. Facts only from `knowledge/`.

## Steps
Run this in a **fresh session** that has not seen the writer's reasoning.
1. For each ticket in `board/qa/` (`scripts/board.py list`): read only the draft and its claims list.
2. `bash scripts/check_all.sh` plus `check_onpage.py`, `check_jsonld.py`, `check_links.py`, `check_claims_coverage.py` on the draft. Any failure => `checks: fail`.
3. `fact-checker` (tier rule: Sonnet-authored -> Opus; comparison/pricing/security/legal claims -> Fable per `config/models.yaml`). Every claim must map to `product-facts.yaml` (verified), an approved claims-register id, or a URL fetched in this check.
4. `claims-auditor` for comparative claims, FTC/review rules, trademark/platform rules and the dark-pattern ban. Register proposals stay `pending-owner`.
5. Record: `BOARD_ROLE=qa .venv/bin/python scripts/board.py qa-verdict <ID> --fact pass|fail --claims pass|fail --checks pass|fail --notes "..."`.
6. All pass => `move <ID> ready`; else `move <ID> draft` (max 2 loops, then escalate to the CMO). Two failures on one ticket => CMO escalation.
7. Compare pages: always Tier B and always the Fable fact-check.

## Final step (always): sync run state
Each scheduled run starts from a fresh checkout, so the next department only sees your work if it is pushed. Run `bash scripts/sync_state.sh qa "<what this run did>"`. It commits ONLY board/, content/, calendar/, offpage/, geo/, seo/, analytics/, reports/, runs/ and knowledge/competitors/ and pushes to `main` (rebasing first). If it prints REFUSED or a rebase conflict, stop and report it; never force-push, never stage anything else, never edit config/ or .claude/. Under DRY_RUN or global_pause it does nothing.
