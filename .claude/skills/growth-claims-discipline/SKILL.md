---
name: growth-claims-discipline
description: How every claim must be sourced in Joiyn growth content. Load before drafting or checking any factual statement, price, comparison or security wording.
---
# Claims discipline
1. Every number, price, capability, integration, comparison or security statement needs a source: `knowledge/product-facts.yaml` (status `verified`), an approved id in `knowledge/claims-register.yaml`, or a URL fetched in this run.
2. Put the ref AFTER the claim, in the same sentence: `Agency is $89 per month [CL-003].` (`scripts/check_claims_coverage.py` enforces).
3. Items marked `needs-owner-verification` are NOT usable in public copy. Entry-plan price is blocked until PF-012 is resolved.
4. Plans, prices and limits come from `GET https://api.joiyn.ai/api/plans`, not memory.
5. Competitor facts: competitor's own public page, URL + retrieved_at, stale after 30 days, nominative trademark use, quotes <= 15 words.
6. Never say SOC2 certified/compliant/audited. At most 'SOC2-aligned controls' once the owner verifies PF-014.
7. Unknown => `[NEEDS INPUT: ...]`. Compare, pricing and security content is Tier B and gets the Fable fact-check.
