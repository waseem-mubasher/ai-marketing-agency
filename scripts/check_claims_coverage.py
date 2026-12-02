#!/usr/bin/env python3
"""Claims coverage + price check + competitor staleness.
- Frontmatter `claims:` ids must exist in claims-register with status approved and a real approver.
- Body `[CL-nnn]` refs must resolve.
- Any line with a statistic/price/count must carry a [CL-nnn] ref or an https URL.
- Plan prices must match knowledge/product-facts.yaml plan_prices_usd.
- Competitor facts older than stale_after_days fail (--stale).
"""
import re, sys, datetime as dt
from _lib import *

STAT = re.compile(r"(\$\s?\d[\d,.]*|\b\d[\d,.]*\s?%|\b\d+\s+(clients?|agencies|onboardings?|customers?|users?)\b)", re.I)
PLAN_A = re.compile(r"\b(Solo|Free|Agency|Pro|Enterprise)\b[^.\n]{0,40}?\$\s?([\d,]+)", re.I)
PLAN_B = re.compile(r"\$\s?([\d,]+)[^.\n]{0,40}?\b(Solo|Free|Agency|Pro|Enterprise)\b", re.I)

def register():
    """CLAIMS_REGISTER env var (repo-relative) lets tests use a fixture register; never set it in production runs."""
    import os
    return {c["id"]: c for c in load_yaml(os.environ.get("CLAIMS_REGISTER", "knowledge/claims-register.yaml"))["claims"]}

def usable(c):
    return c.get("status") == "approved" and not str(c.get("approved_by", "pending")).startswith("pending")

def scan_prices(text, r, allowed):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if re.search(r"examplecompetitor|competitor", line, re.I): continue
        hits = [(m.group(1).title(), m.group(2)) for m in PLAN_A.finditer(line)] + \
               [(m.group(2).title(), m.group(1)) for m in PLAN_B.finditer(line)]
        for plan, amt in hits:
            n = int(amt.replace(",", ""))
            if plan not in allowed: out.append(f"{r}:{i} price ${n} stated for '{plan}' which has no verified price (PF-012/PF-011)")
            elif n not in allowed[plan]: out.append(f"{r}:{i} wrong {plan} price ${n}; allowed {allowed[plan]}")
    return out

def scan_text(body, fm, r, reg=None, allowed=None, require_claims=True):
    """Coverage check on already-parsed text (used by the board ready-gate)."""
    reg = reg or register(); allowed = allowed or load_yaml("knowledge/product-facts.yaml")["meta"]["plan_prices_usd"]
    out = scan_prices(body, r, allowed)
    for cid in fm.get("claims", []) or []:
        if cid not in reg: out.append(f"{r}: frontmatter claim {cid} not in register")
        elif not usable(reg[cid]): out.append(f"{r}: claim {cid} not approved (status/approver pending)")
    for cid in set(re.findall(r"\[(CL-\d+)\]", body)):
        if cid not in reg: out.append(f"{r}: body ref {cid} not in register")
        elif not usable(reg[cid]): out.append(f"{r}: body ref {cid} not approved")
    if (require_claims and fm.get("claims") is not None) or "[CL-" in body:
        # Convention: the [CL-nnn] ref or URL FOLLOWS the statistic, within the same sentence.
        for i, line in enumerate(body.splitlines(), 1):
            for m in STAT.finditer(line):
                rest = re.split(r"(?<=[.!?])\s", line[m.end():], maxsplit=1)[0]
                nxt = STAT.search(rest)
                window = rest[:nxt.start()] if nxt else rest
                if "[CL-" not in window and "http" not in window:
                    out.append(f"{r}:{i} uncovered statistic/price/count '{m.group(0)}' (needs [CL-nnn] or URL after it)")
    return out

def scan(paths=None, require_claims=True):
    out = []
    for f in iter_files(paths or ["content", "board"]):
        if f.suffix != ".md" or f.name.endswith(".verdict.md"): continue
        fm, body = split_frontmatter(read(f))
        out += scan_text(body, fm, rel(f), require_claims=require_claims)
    return out

def stale(today=None, path="knowledge/competitors"):
    today = today or dt.date.today(); out = []
    for f in (ROOT / path).glob("*.yaml"):
        d = yaml.safe_load(f.read_text()); lim = d.get("stale_after_days", 30)
        for fact in d.get("facts", []):
            ra = fact["retrieved_at"]; ra = ra if isinstance(ra, dt.date) else dt.date.fromisoformat(str(ra))
            if (today - ra).days > lim:
                out.append(f"{rel(f)}: {fact['id']} retrieved {ra} is {(today-ra).days}d old (> {lim}); compare pages must be marked unverified")
    return out

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = scan(args or None)
    if "--stale" in sys.argv: out += stale()
    sys.exit(report(out, "claims-coverage"))
