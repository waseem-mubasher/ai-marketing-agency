---
name: growth-answer-page
description: How to produce a Joiyn answer page (question-shaped, AI-citable) as a draft plus the PR registration notes. Use for /seo-run answer tickets.
---
# Answer page
Pattern file: `<site-repo>/src/pages/answers/HowToGetClientGoogleAdsAccess.tsx` (read it; copy structure, change copy only).
Draft contract (what the writer returns): frontmatter `title` (<=60), `description` (70-160), `claims`; body with one H1 (the question), a direct answer <=60 words first, numbered steps, FAQ block (becomes FAQPage JSON-LD), related links.
Publishing note: until the design notes exists a new page is a TSX copy of the pattern file under `src/pages/answers/` PLUS two registration lines (`src/App.tsx` route, `vite.config.ts` SSG list) that the growth PR may NOT contain (Tier C). List the exact lines under `## registration` in the PR body for the owner. The sitemap entry is allowed in the PR.
Write one page for people and engines: normal headings and paragraphs, no AI-only variants, no chopped fragments. The FAQ is visible content with matching FAQPage JSON-LD for machine readers; do not promise Google FAQ rich results (see `growth-geo-checklist`).
Colours and fonts only from `src/theme/tokens.ts`; 44px targets; responsive 320-1440.
