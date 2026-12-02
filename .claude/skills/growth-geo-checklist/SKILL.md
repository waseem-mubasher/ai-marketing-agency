---
name: growth-geo-checklist
description: GEO/AEO working rules for Joiyn - AI crawler access by purpose, how to probe AI answers without fooling ourselves, the visibility ladder, prompt portfolio, and which schema types to trust. Use for /geo-run and the citation-prober, crawler-guard, entity-schema-auditor, answer-spec-writer and source-mapper roles.
---
# GEO checklist
Reference only (never quote or cite as fact): `the upstream marketingskills repo (see THIRD_PARTY_NOTICES.md)` and `schema/`. Hand-merged 2026-12-02 from marketingskills@68882ca. Statements below about vendors' behaviour (Google, OpenAI) are upstream's and change often: before stating any of it outside this repo, check the vendor's own current documentation.

## 1. Crawler access (crawler-guard)
Treat AI user agents by purpose, not as one group:
- search discovery: OAI-SearchBot, PerplexityBot, Claude-SearchBot, meta-webindexer, plus normal search crawlers;
- user-triggered retrieval: ChatGPT-User, Claude-User, Perplexity-User, meta-externalfetcher;
- model training: GPTBot, ClaudeBot, meta-externalagent;
- Google-Extended (a Gemini control; does not affect Search ranking).
Default is one wildcard `User-agent: *` rule that allows; add named groups only for deliberate exceptions (a named group replaces the `*` rules for that bot, and an allow-list of named crawlers silently excludes engines that run their own). Check robots.txt, WAF and Cloudflare rules separately for each purpose group. Blocking a training crawler does not necessarily block citations. Any change is a Tier C ticket for the owner, never an edit by an agent. Cloudflare's managed robots can shadow `public/robots.txt` (known on joiyn.ai): compare the live file to the repo.
Core content must be in the initial HTML (prerendered), not only after JavaScript.

## 2. Probing (citation-prober)
- AI answers vary run to run. Run each prompt 3-5 times per engine and report a rate with its sample size ("cited 3/5, n=5"); never report one run as a result.
- Classify each result on the ladder: retrieved (invisible) < cited (our page is a source) < mentioned (brand named) < recommended (on the shortlist) < recommended-against. Citation does not equal recommendation. Record the framing around mentions (favourable, neutral, hedged, negative), not only counts.
- Log visibility %, never rank. Record engine, date, prompt id, run count and the exact cited URLs.
- A weakness models repeat about Joiyn is a PMM/product ticket, answered in public with specifics from a real person. Never fabricate mentions, reviews or "independent" sites.

## 3. Prompt portfolio (`geo/prompts.yaml`, the owner approves the seed)
Build prompts from real buyer language (sales and support questions, community threads, objections), not by turning keywords into questions. Cover intent families: category discovery, problem research, comparisons and alternatives, "best for" recommendations, trust and risk ("is Joiyn legit"), price and limits, compatibility ("does it work with X"), implementation. Weight by business value, not volume. Cohorts: stable core (versioned, the reported trend, changes only by version bump) and exploratory (rotates, promote when valuable). Track a few prompts multi-turn, since buying conversations are not single prompts.

## 4. What not to do
- No separate content "for AI"; the same page serves people and engines. Do not chop pages into AI-bait fragments.
- No scaled thin pages (Phase 1 page cap stands). Listicle and comparison formats are heavily over-produced; engines reportedly discount them, so every compare page must carry primary-source facts and a verifiable table, and we do not publish "best X" lists ranking ourselves first.
- No inauthentic mentions or reviews.
- Third-party statistics (citation shares, conversion multipliers, platform studies) are practitioner or vendor research: never put them in Joiyn copy or claims.

## 5. Schema (entity-schema-auditor, answer-spec-writer)
- Schema must match visible content; JSON-LD, server-rendered or prerendered; validate with the Schema.org validator (and Rich Results Test only for features Google still supports); `scripts/check_jsonld.py` stays the gate.
- Per upstream (verify at Google's docs before relying): FAQPage no longer earns Google FAQ rich results (since May 2026); HowTo rich results retired (2023); WebSite SearchAction sitelinks box retired (2024). These types may still describe matching visible content for other consumers. Keep visible FAQ blocks on answer pages, keep their JSON-LD, but never promise or report a rich result from them, and never add a retired type to chase a Google feature.
- Software pages: SoftwareApplication with `offers` matching verified plan data (Solo free; paid prices from `/api/plans`). The geo dry-run saw `lowPrice: 39` live: that is a ticket until corrected.
- Keep Organization/sameAs and the "not the accounting or recruiting product" disambiguation (PF-004) consistent with `knowledge/positioning.md`.
