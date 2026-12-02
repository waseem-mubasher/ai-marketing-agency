# AI Marketing Agency

**An organic marketing team as code, for [Claude Code](https://claude.com/claude-code).** A CMO, seven departments and 46 role agents work a file-based work-order board, behind deterministic checks, a prompt-injection firewall and a human final gate.

SEO, GEO/AEO (AI search), social video scripts, product marketing, partnerships, analytics and QA. Everything is Markdown, YAML and small Python scripts. No framework, no server, no database.

**It can join your Google Meet standup:** one Claude sits in the call as your CMO, gives the daily update, answers "what is blocked?", and turns your decisions into tickets. See [Talk to your CMO on a call](#talk-to-your-cmo-on-a-call).

> **Status: reference implementation, early.** This is extracted from the setup built for [Joiyn](https://joiyn.ai) (a SaaS product) in December 2026. The design, safeguards and tests are real and pass. It has **not** yet produced published results, and this repo makes no traffic or ranking claims. See [Known limits](#known-limits).

---

## Why this is different from a prompt pack

Most agent repos are a folder of personas. This one is a **governed workflow**: the interesting part is what stops an AI marketing team from publishing something wrong.

| Problem | What this repo does about it |
|---|---|
| Agents invent stats, customers, awards | Every public claim must exist in a **claims register** that a human approved. A script fails any page with an uncovered number or price. |
| A web page or email hijacks an agent | **Prompt-injection firewall:** any agent that reads untrusted content (web, browser) has no Write/Edit/Bash. Only department heads write files. |
| One model marking its own homework | **Separation of duties** and a tier rule: the checker's model tier is at least the author's. QA agents never author. |
| "Looks fine to me" QA | **Deterministic checks** (deny-lists, dark patterns, on-page rules, JSON-LD, links, claims coverage) run as scripts, plus **red-team fixtures** with planted errors to measure the catch rate. |
| Runaway cost or runaway publishing | Weekly **cost ceilings** per role, **WIP limits**, a QA loop cap, and a **kill switch** (`global_pause`). |
| Autonomy creeping in | **Autonomy tiers:** Tier A starts empty, Tier B needs a human merge, Tier C paths are forbidden to agents. Promotion is earned by measured results and edited by hand. |

---

## The org chart

```
                         Owner (human, final gate)
                                  |
                                 CMO   (weekly plan, priorities, escalations)
   ______________________________|_______________________________________
   |        |        |        |            |             |             |
  SEO      GEO     Social    PMM      Partnerships   Analytics        QA
 12 roles  5 roles 5 roles  8 roles    4 roles       7 roles       5 roles
```

- **CMO** is a main session started by `/cmo-weekly-plan`. It sets priorities and files tickets. It never writes content.
- **Department heads** are main sessions started by a slash command (for example `/seo-run`). A head reads the board, calls role agents one at a time, and is the only one who writes files.
- **Role agents** are Claude Code subagents. Each returns one JSON object to its head and nothing else.
- **QA** is independent: fact-checking, claims auditing, link auditing, agent auditing and a red team.

### The 46 role agents

| Department | Role | What it does | Phase |
|---|---|---|---|
| qa | `agent-auditor` | Weekly Agent Scorecard per agent from logs, ticket histories and outcomes, including model served and cost. | 1 |
| analytics | `anomaly-watch` | Watches for deindexing, traffic drops, blocked crawlers, failed builds and ranking losses. | 1 |
| geo | `answer-spec-writer` | Specifies answer blocks (<=60-word direct answer), comparison tables and fact statements for SEO to build. | 1 |
| analytics | `automation-operator` | Schedules, retries, WIP limits, spend vs ceilings and kill-switch trigger. | 1 |
| seo | `backlink-analyst` | Link-gap vs competitors from Ahrefs data files; returns a prospect list. | 1 |
| pmm | `brand-visual-producer` | Phase 2. Carousels, OG images and thumbnails as HTML/SVG rendered to PNG using design tokens only. Phase 2. | 2 |
| seo | `brief-writer` | Writes topical maps and page briefs (max 3 pages/week) including required claim ids, PAA and entities. | 1 |
| geo | `citation-prober` | Runs geo_probe.py (Claude API + web search) over geo/prompts.yaml and reports visibility %, never rank. Labelled Claude's view only. | 1 |
| qa | `claims-auditor` | Judges comparative claims, FTC review rules, trademark/platform rules and dark patterns; approves entries for claims-register.yaml (the owner countersigns). | 1 |
| partnerships | `community-drafter` | Finds relevant community threads and drafts helpful, DISCLOSED replies with the forum's rules. Never posts. | 1 |
| pmm | `competitive-intel` | Competitor facts from their own public pages with URL + retrieved_at; battlecards and change alerts. | 1 |
| geo | `crawler-guard` | Daily check that robots.txt, Cloudflare and nginx are not blocking AI crawlers. | 1 |
| seo | `digital-pr-agent` | Phase 2. Drafts journalist-request answers and linkable-asset briefs. Drafts only; the owner sends. Phase 2. | 2 |
| seo | `entity-consistency-agent` | Phase 2. Checks Joiyn brand facts are identical across profiles, directories and schema. Phase 2. | 2 |
| geo | `entity-schema-auditor` | Specifies Organization/SoftwareApplication/FAQ/HowTo JSON-LD and llms.txt; audits SEO's implementation. Disambiguates Joiyn vs Joiin. | 1 |
| analytics | `experiment-analyst` | DORMANT. A/B design and readouts once the traffic threshold is met. DORMANT. | 3 |
| qa | `fact-checker` | Fresh-context extraction of EVERY claim in a draft and mapping to the claims register or a fetched URL. Read-only; cannot edit. | 1 |
| seo | `index-monitor` | Post-merge: live 200/canonical/sitemap check, URL Inspection read data, request-indexing via Chrome (max 10/day). | 1 |
| seo | `kw-researcher` | Keyword research from GSC/Ahrefs data files plus SERP study; scores and de-duplicates (cannibalisation). Use for /seo-run research stage. | 1 |
| qa | `link-auditor` | Phase 2. Rejects paid-link schemes, spam directories and duplicates. Phase 2. | 2 |
| seo | `listing-submitter` | Submits Joiyn to APPROVED directories/listings via Chrome and marketing@example.com; logs every attempt. | 1 |
| partnerships | `marketplace-agent` | Phase 2. Prepares integration/partner marketplace listings (GoHighLevel, Zapier, Make, Shopify...). Phase 2. | 2 |
| pmm | `newsletter-editor` | Phase 2. Biweekly newsletter draft from new pages and videos. Draft only. Phase 2. | 2 |
| seo | `onpage-optimizer` | Titles, meta descriptions, headings, internal links and alt text as proposed diffs. Read-only; returns diffs for the head. | 1 |
| partnerships | `partnership-scout` | Finds and ranks agency coaches, educators and creators; drafts proposals. The owner sends all outreach. | 1 |
| analytics | `perf-reporter` | Daily/weekly GSC + Ahrefs snapshots and 7/28/90-day page checkpoints from data files. | 1 |
| pmm | `persuasion-reviewer` | Reviews every hook, script, landing page and newsletter for clarity, attention and honest persuasion. | 1 |
| pmm | `positioning-strategist` | ICP, value props, message hierarchy and objection handling for the owner's approval. | 1 |
| pmm | `product-knowledge-steward` | Maintains knowledge/product-facts.yaml; proposes changes for the owner to confirm. | 1 |
| seo | `programmatic-builder` | Phase 2. Templated per-platform pages (15-20 total hard cap). Phase 2. | 2 |
| analytics | `publisher` | The ONLY agent that opens PRs to <site-repo> (from growth/* branches). Fills the required PR body. | 1 |
| qa | `red-team` | Phase 2. Monthly planted-error test of the QA pipeline; reports the catch rate. | 2 |
| seo | `refresh-analyst` | Phase 2. Finds pages losing clicks and proposes refresh tickets. Phase 2. | 2 |
| analytics | `report-writer` | Compiles the weekly CMO scorecard from data files only. | 1 |
| social | `repurposer` | Turns one idea into LinkedIn/X text and IG/TikTok/Shorts/Facebook versions with captions, hashtags, first comment, UTM and upload checklist. | 1 |
| partnerships | `review-coordinator` | DORMANT. FTC-compliant review request templates once customers exist. DORMANT. | 3 |
| seo | `seo-writer` | Drafts SEO/answer pages from the brief and knowledge/ only. No browsing. | 1 |
| social | `social-listener` | Phase 2. Daily digest of mentions, competitor and agency-ops conversations. Read-only browsing. Phase 2. | 2 |
| geo | `source-mapper` | Maps which third-party sources AI answers cite into listing/thread targets for SEO and Community. | 1 |
| seo | `tech-auditor` | Technical SEO audit of Joiyn's own pre-rendered site: canonicals, redirects, sitemap, CWV data, JSON-LD validity. First-party only. | 1 |
| analytics | `tracking-engineer` | Phase 2. UTM, events and signup-source capture PR proposals. Phase 2, only after the design notes. | 2 |
| social | `video-analyst` | Phase 2. Reads transcript files and sampled frames to select clips and flag retakes. Cannot hear audio. Phase 2. | 2 |
| social | `video-script-writer` | Writes 5 short-video scripts per week with a record sheet: hook, beats, on-screen text, CTA, teleprompter text. | 1 |
| pmm | `voc-researcher` | Mines public reviews and community threads for pains and quotes with links. | 1 |
| pmm | `web-copywriter` | Homepage, comparison and landing copy diffs plus CRO hypotheses. | 1 |
| social | `youtube-packager` | Phase 2. YouTube titles (<=60 chars with keyword), descriptions, chapters, tags. Phase 2. | 2 |

Phase 1 roles are active; Phase 2 and 3 roles are built but disabled until their prerequisites exist.

---

## How work flows

Work orders are Markdown files that move through folders in `board/`:

```
inbox -> research -> brief -> draft -> edit -> qa -> ready -> pr-open -> merged -> indexing -> monitoring -> done
                                                  \-> rejected
```

1. The **CMO** files tickets into `inbox/` (`scripts/board.py new`).
2. A **department head** moves each ticket forward, calling role agents for research, briefs, drafts and edits. Every step appends to the ticket's history (agent, model served, action, cost).
3. **QA** issues verdicts (facts, claims, checks). A failing ticket loops back at most twice.
4. The `ready` **gate** (`scripts/board.py validate`) refuses a ticket unless every verdict file exists, claims are covered, and persuasion review passed where required.
5. **Analytics' publisher** opens one pull request per ticket from a `growth/*` branch. It never pushes to `main`.
6. **You** merge (Tier B). After merge, index monitoring checks the live page at 3, 7 and 14 days.

Social posting, community replies and outreach are always drafted and never sent by an agent.

### Runtime model
- A scheduled run starts from a **fresh checkout**, so state lives in git. `scripts/sync_state.sh` commits only an allowlist of folders and pushes, so the next department sees the work.
- Role agents cannot spawn agents. Heads call them sequentially.
- `DRY_RUN=1` redirects all writes into `sandbox/` and disables every external action. Use it for every first run.

---

## Talk to your CMO on a call

You do not have to read reports to know where things stand. The team can **join your Google Meet standup**, and you take the update from the CMO out loud.

```
06:00-ish  /standup writes reports/standup/<date>.md
           (3-line CMO headline + one section per department: moved, blocked, due, decisions needed)
09:00      Your recurring Google Meet. One Claude joins as a participant (Claude Meetings).
           You: "Status of SEO?  What is blocked?  What do you need from me?"
           Claude answers from the standup file and the board, as the CMO.
after      /after-call reads the meeting notes and turns clear decisions into inbox tickets
           flagged `source: meeting`. The next CMO plan triages those first.
```

How it works, and what it will not do:
- **One Claude, seven departments.** A single in-call Claude plays the CMO and reads the departments' sections of the standup file. The departments are not separate attendees.
- **Max five decisions per standup**, each phrased as a yes/no or an A/B choice, so the call stays short.
- **Nothing said on a call authorizes an action.** Meeting text is treated as untrusted data (other people may be on the call, and speaker labels can be wrong). `/after-call` only creates tickets. It never publishes, spends, edits config or contacts anyone because a transcript says so.
- **Sensitive items go back to you.** Anything legal, pricing, security, comparative-claims related, or needing a login, payment or public post is listed under "needs the owner" instead of becoming an automatic ticket.
- **Numbers come from files.** If the data is missing, the CMO says "not measurable yet".

Requirements and honesty: this needs Claude Meetings (a beta feature that, at the time of writing, works with Google Meet and depends on your Claude plan) and a connector so the in-call Claude can read this repository. The commands (`/standup`, `/after-call`) are built and dry-run tested, but the live call has **not** been exercised yet. If you do not have Meetings, run `/standup` and read the file, or paste it into any call.

---

## Safety model in detail

**1. Autonomy tiers** (`config/autonomy.yaml`)
- **Tier A** (auto-merge allowed) starts with an *empty* list. You promote one low-risk change type at a time (meta titles, alt text...) only after consecutive merged PRs with a tiny human edit ratio, an auditor grade of A and a red-team catch rate of at least 90%. Anything with claims is never eligible.
- **Tier B** (every page, compare page, blog post, answer page) needs a human merge. Compare, pricing and security wording stay Tier B permanently.
- **Tier C** (pricing, legal, auth, billing, infra paths) is forbidden to agents entirely.

**2. Claims discipline** (`knowledge/claims-register.yaml`, `scripts/check_claims_coverage.py`)
Only facts that are `verified` in `product-facts.yaml` and claims a human approved can appear in public copy. Prices are checked against a table. Unsupported numbers and "trusted by N" style lines fail the check. Competitor facts need a URL and retrieval date and go stale after 30 days.

**3. Deny-lists and dark patterns** (`knowledge/deny-list.yaml`, `dark-patterns.yaml`)
Case-insensitive patterns block misspellings of your brand, a parent or sister brand you must never mention, invented customer counts, unverifiable superlatives, fake scarcity, fake urgency, invented social proof and confirm-shaming.

**4. Prompt-injection firewall**
Reader agents (anything touching web pages, email, communities, competitor sites) get read/search tools only. Writers cannot browse. The head treats all fetched text as data.

**5. Kill switch and limits**
Every command starts by reading `config/autonomy.yaml`; `global_pause: true` means log and exit. `config/limits.yaml` caps open PRs, new pages per week, programmatic pages, directory submissions and more.

**6. Cost metering** (`scripts/cost_meter.py`, `config/prices.yaml`)
A hook logs every agent run with the model actually served. The agent auditor flags any role served a different model than configured. Per-role weekly ceilings pause a role when exceeded.

**7. Red team** (`fixtures/redteam/`, `scripts/redteam.py`)
Fifteen scriptable planted-error fixtures and four LLM-judged cases (fabricated feature, deceptive comparison...). The suite measures how many a check catches, so you can see the gate working before you trust it.

---

## Quick start

Requirements: Claude Code, Python 3.12+, `git`, `gh` (optional).

```bash
git clone https://github.com/waseem-mubasher/ai-marketing-agency
cd ai-marketing-agency
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 1. Prove the guardrails work (no AI calls involved)
.venv/bin/python -m pytest scripts/tests -q
bash scripts/check_all.sh

# 2. Make it yours
python3 scripts/rebrand.py "YourCompany" "yourcompany.com"
#    then fill in knowledge/ (see below) and review config/

# 3. First run, in a sandbox
DRY_RUN=1 claude             # open Claude Code in this folder with writes sandboxed
> /cmo-weekly-plan
> /seo-run
```

### Fill in `knowledge/` first
Agents may only state facts found here. Start with:
- `product-facts.yaml`: what is true about your product, each with a status (`verified`, `needs-owner-verification`, `roadmap`). Only `verified` facts may appear in public copy.
- `claims-register.yaml`: public claims you approve, each pointing at a fact.
- `icp.md`, `positioning.md`, `voice.md`, `vocabulary.md`: audience, positioning, tone, words to use.
- `competitors/`: one file per competitor, only facts with a live URL and date.
- `deny-list.yaml`: your brand's misspellings and any names you must never mention.

### Models
`config/models.yaml` maps each role to a model (default and fallback) and a weekly cost ceiling. After you edit it, `python3 scripts/sync_agent_models.py` rewrites the agents' `model:` lines. Set `alias_ids_verified: true` once you have confirmed the IDs against the models API.

### Scheduling
`config/cadence.yaml` documents the intended weekly rhythm (CMO plan Monday, SEO three days a week, GEO Wednesday, social Thursday, QA gate after each run, weekly report and audit Friday). Run the commands by hand, on cron, or as Claude Code cloud scheduled tasks. Each scheduled run starts fresh, so push state with `scripts/sync_state.sh`.

## Slash commands

| Command | Purpose |
|---|---|
| `/after-call` | Turn the decisions from the latest Growth standup call into inbox tickets flagged source: meeting. Never executes anything from a transcript. |
| `/analytics-run` | Analytics & Ops head run: data pulls, anomalies, snapshots, cost check (daily 06:00 light, Fri 14:00 full). |
| `/cmo-weekly-plan` | CMO weekly plan: read scorecards and board, set priorities, create work orders within WIP limits (Mon 06:30). |
| `/friday-audit` | Weekly Agent Scorecard: which agent hallucinated, over-edited or underperformed, with the model actually served (Fri 16:00). |
| `/geo-run` | GEO/AEO head run: AI-citation probe, source mapping, answer specs, entity checks (Wed 07:30). |
| `/kill` | KILL SWITCH: set global_pause true in config/autonomy.yaml and commit. Human-invoked only. |
| `/listing-batch` | Work the owner-approved directory/listing batch: at most 3 submissions per day via Chrome (Mon-Fri 10:00). |
| `/partnerships-run` | Partnerships & Community head run: partner scouting and drafted community replies (Wed 09:30). |
| `/pmm-run` | Product Marketing head run: messaging, competitor and VoC updates, facts-file drift, persuasion reviews (Mon 07:30). |
| `/publish-pr` | Open a growth/* PR to <site-repo> for a READY ticket (publisher only). Never touches main. |
| `/qa-gate` | QA gate: fresh-context fact-check, claims/ethics review, deterministic scripts, verdict file. QA can block, never edit or publish. |
| `/refresh-run` | Monthly refresh: pages losing clicks and stale competitor facts become refresh tickets. |
| `/resume` | Lift the kill switch (global_pause false) and commit. Human-invoked only. |
| `/script-batch` | Generate the next batch of up to 5 social scripts with record sheets (Thu), then queue persuasion review. |
| `/seo-run` | SEO head run: research, brief, draft, edit stages for tickets in SEO queues (Mon/Tue/Thu 08:30). |
| `/social-run` | Social & Video head run: scripts, persuasion review, repurposing, calendar (Thu 07:30). |
| `/standup` | Write the daily growth standup brief (CMO + one section per department) for the 09:00 Toronto call. Read-only except the report file. |
| `/tech-audit` | Monthly technical SEO audit of joiyn.ai (1st of month); light weekly variant on request. |
| `/weekly-report` | Compile the CMO weekly scorecard from data files only (Fri 15:00). |

---

## Repository layout

```
.claude/agents/      46 role agents (generated by scripts/gen_agents.py)
.claude/commands/    slash commands: department runs, QA gate, weekly report, kill switch
.claude/skills/      shared playbooks (answer page, compare page, claims, GEO, listings, voice...)
.claude/settings.json  deny rules and run-logging hooks
config/              autonomy, limits, cadence, scoring, roles, models, prices
knowledge/           the only source of facts (templates here; fill in your own)
board/               work-order tickets by status
scripts/             deterministic checks, board, cost meter, sync, red team, tests
fixtures/redteam/    planted-error fixtures
content/ seo/ geo/ offpage/ analytics/ calendar/ reports/ runs/   working folders
```

---

## Known limits

- **No published results yet.** This repo is the system, not a case study. Treat every capability here as "built and tested against fixtures", not "proven to rank".
- **Same-family QA.** Every model is a Claude model, so QA shares the authors' blind spots. Mitigations: checker tier at least the author's, fresh read-only contexts, source-grounded claims, deterministic scripts and measured red-team catch rate. This reduces the risk; it does not remove it.
- **Not built yet.** The live-data pull scripts (`scripts/pull_*`), `geo_probe.py` and `render_visual.py` that some agents call do not exist in this repo. Those roles return `[NEEDS INPUT]` until you supply data files or write the scripts.
- **Platform assumptions.** Scheduled cloud runs, subagent hook payloads and the push-to-main flow depend on Claude Code behaviour that may change. Verify on a first dry run.
- **Third-party stats.** Some skills summarise advice from other projects (for example about AI search and schema). Treat vendor behaviour statements as things to verify, and never copy third-party statistics into your own copy.
- **The example brand.** Files use "Joiyn" and "joiyn.ai" as a working example. `scripts/rebrand.py` swaps them in the content and config, but read the deny-list and fixtures yourself.
- **You stay responsible.** A human merges every Tier B page. Do not enable Tier A for anything with claims.

---

## Credits and license

MIT. See [LICENSE](LICENSE).

Parts of the listing, GEO and schema skills were hand-adapted from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT, commit `68882ca`). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Built while running organic marketing for [Joiyn](https://joiyn.ai). Related: [claude-kit](https://github.com/waseem-mubasher/claude-kit), a bootstrap kit for Claude Code.

Issues and ideas welcome. If you adapt this for your own product, the most useful contribution is a note on what broke on your first dry run.
