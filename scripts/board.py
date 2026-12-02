#!/usr/bin/env python3
"""Work-order board: tickets are markdown files in board/<status>/<ID>.md. Enforces the design notes.
Usage:
  board.py new --dept seo --type page-new --owner seo-writer [--priority 2] [--title T] [--tier B] [--persuasion required|n/a]
  board.py move ID TO [--reason R]
  board.py history ID --agent A --model M --action X [--notes N] [--sources U,U] [--cost 0.4]
  board.py qa-verdict ID --fact pass|fail --claims pass|fail --checks pass|fail [--notes N]      (BOARD_ROLE=qa only)
  board.py persuasion ID pass|revise                                                              (BOARD_ROLE=pmm only)
  board.py validate ID        # the `ready` gate
  board.py list
BOARD_ROLE env (cmo|seo|geo|social|pmm|partnerships|analytics|qa) = who is acting. Heads only; role agents never call this."""
import argparse, datetime as dt, os, re, sys, yaml
from pathlib import Path
from _lib import ROOT, load_yaml, split_frontmatter, write_root
import check_claims_coverage as cc

CHAIN = ["inbox", "research", "brief", "draft", "edit", "qa", "ready", "pr-open", "merged", "indexing", "monitoring", "done"]
STATUSES = CHAIN + ["rejected"]
DEPTS = ["seo", "geo", "social", "pmm", "partnerships", "analytics", "qa"]
TZ = dt.timezone(dt.timedelta(hours=-5))  # America/Toronto standard offset; logs carry full ISO timestamps
def BOARD():
    """DRY_RUN=1 moves the whole board under sandbox/ so dry-runs never touch real tickets."""
    b = write_root() / "board"
    for st in STATUSES: (b / st).mkdir(parents=True, exist_ok=True)
    return b

class BoardError(Exception): pass

def now(): return dt.datetime.now(TZ).isoformat(timespec="seconds")

def find(tid):
    for st in STATUSES:
        p = BOARD() / st / f"{tid}.md"
        if p.exists(): return p, st
    raise BoardError(f"ticket {tid} not found")

def load(p):
    fm, body = split_frontmatter(p.read_text(encoding="utf-8"))
    return fm, body

def save(p, fm, body):
    p.write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n" + body, encoding="utf-8")

def role():
    r = os.environ.get("BOARD_ROLE", "")
    if r not in DEPTS + ["cmo"]: raise BoardError("set BOARD_ROLE to your department (heads only)")
    return r

def paused():
    return bool(load_yaml("config/autonomy.yaml").get("global_pause"))

def count(*sts):
    return sum(1 for st in sts for f in (BOARD() / st).glob("*.md"))

def next_id(dept):
    y = dt.date.today().year; n = 0
    for st in STATUSES:
        for f in (BOARD() / st).glob(f"{dept.upper()}-{y}-*.md"):
            m = re.fullmatch(rf"{dept.upper()}-{y}-(\d+)", f.name.removesuffix(".verdict.md").removesuffix(".md"))
            if m: n = max(n, int(m.group(1)))   # *.verdict.md files share the ticket id; never crash on them
    return f"{dept.upper()}-{y}-{n+1:04d}"

def new(a):
    if paused(): raise BoardError("global_pause is true")
    if role() not in ("cmo", a.dept): raise BoardError("only the CMO or the owning head may create a ticket")
    if a.dept not in DEPTS: raise BoardError(f"unknown dept {a.dept}")
    tid = next_id(a.dept)
    fm = {"id": tid, "type": a.type, "dept": a.dept, "requested_by": role(), "priority": a.priority, "status": "inbox",
          "owner_agent": a.owner, "source": a.source, "created": dt.date.today().isoformat(), "due": a.due, "target": {}, "inputs": [], "claims": [],
          "tier": a.tier, "persuasion_review": a.persuasion, "qa": {}, "history": []}
    p = BOARD() / "inbox" / f"{tid}.md"; save(p, fm, f"# {a.title or tid}\n")
    print(tid)

def can_move(fm, cur, to):
    if to == "rejected": return
    if cur == "qa" and to == "draft":
        if int(fm.get("qa_loops", 0)) >= load_yaml("config/limits.yaml")["max_qa_loopbacks"]:
            raise BoardError("max QA loop-backs reached: escalate to CMO")
        return
    i, j = CHAIN.index(cur), CHAIN.index(to)
    if j <= i: raise BoardError(f"backward move {cur}->{to} not allowed (only qa->draft)")
    if j > i + 1 and not (cur in ("inbox", "research", "brief") and to in ("research", "brief", "draft")):
        raise BoardError(f"cannot skip stages {cur}->{to}")

def move(a):
    if paused(): raise BoardError("global_pause is true")
    p, cur = find(a.id); fm, body = load(p); r = role()
    if to := a.to:
        if to not in STATUSES: raise BoardError(f"unknown status {to}")
    if cur == "qa" and r != "qa": raise BoardError("tickets in qa are moved by the qa head only")
    if cur != "qa" and r not in (fm["dept"], "cmo"): raise BoardError(f"{r} may not move a {fm['dept']} ticket")
    if to == "rejected" and not a.reason: raise BoardError("rejected needs --reason")
    can_move(fm, cur, to)
    lim = load_yaml("config/limits.yaml")
    if to in ("draft", "edit") and cur not in ("draft", "edit") and count("draft", "edit") >= lim["max_tickets_draft_plus_edit"]:
        raise BoardError("WIP limit: draft+edit already at max")
    if to == "pr-open" and count("pr-open") >= lim["max_open_growth_prs"]:
        raise BoardError("WIP limit: max open growth PRs")
    if to == "ready": validate_ready(a.id, fm, body)
    if cur == "qa" and to == "draft": fm["qa_loops"] = int(fm.get("qa_loops", 0)) + 1; fm["qa"] = {}
    fm["status"] = to
    if a.reason: fm["reason"] = a.reason
    new_p = BOARD() / to / p.name; save(new_p, fm, body); p.unlink(); print(f"{a.id}: {cur} -> {to}")

def history(a):
    p, st = find(a.id); fm, body = load(p)
    if role() not in (fm["dept"], "cmo", "qa"): raise BoardError("not your ticket")
    e = {"at": now(), "agent": a.agent, "model_served": a.model, "action": a.action, "notes": a.notes or "",
         "sources": [s for s in (a.sources or "").split(",") if s], "cost_usd": a.cost}
    fm.setdefault("history", []).append(e); save(p, fm, body)

def qa_verdict(a):
    if role() != "qa": raise BoardError("verdicts are written by the qa head only")
    p, st = find(a.id)
    if st != "qa": raise BoardError("ticket is not in qa")
    fm, body = load(p)
    fm["qa"] = {"fact_check": a.fact, "claims_ethics": a.claims, "checks": a.checks, "at": now()}
    save(p, fm, body)
    (BOARD() / "qa" / f"{a.id}.verdict.md").write_text(
        f"# QA verdict {a.id}\n\n- fact_check: {a.fact}\n- claims_ethics: {a.claims}\n- checks: {a.checks}\n- at: {now()}\n\n{a.notes or ''}\n", encoding="utf-8")

def persuasion(a):
    if role() != "pmm": raise BoardError("persuasion verdicts are written by the pmm head only")
    p, st = find(a.id); fm, body = load(p); fm["persuasion"] = {"verdict": a.verdict, "at": now()}; save(p, fm, body)

def problems(tid, fm, body):
    out = []
    if not fm.get("history"): out.append("empty history")
    for i, h in enumerate(fm.get("history", [])):
        if not h.get("model_served"): out.append(f"history[{i}] missing model_served")
        if not h.get("agent"): out.append(f"history[{i}] missing agent")
    claims = cc.scan_text(body, fm, f"ticket {tid}")
    out += claims
    q = fm.get("qa") or {}
    for k in ("fact_check", "claims_ethics", "checks"):
        if q.get(k) != "pass": out.append(f"qa.{k} is not pass")
    if not (BOARD() / "qa" / f"{tid}.verdict.md").exists(): out.append("missing QA verdict file")
    if fm.get("persuasion_review") == "required" and (fm.get("persuasion") or {}).get("verdict") != "pass":
        out.append("persuasion verdict required and not pass")
    return out

def validate_ready(tid, fm, body):
    out = problems(tid, fm, body)
    if out: raise BoardError("cannot reach ready: " + "; ".join(out))

def validate(a):
    p, st = find(a.id); fm, body = load(p); out = problems(a.id, fm, body)
    print("READY-GATE FAIL\n  - " + "\n  - ".join(out) if out else "READY-GATE PASS"); return 1 if out else 0

def list_(a):
    for st in STATUSES:
        for f in sorted((BOARD() / st).glob("*.md")):
            if not f.name.endswith(".verdict.md"): print(f"{st:11} {f.stem}")

def main(argv=None):
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    n = sp.add_parser("new"); n.add_argument("--dept", required=True); n.add_argument("--type", required=True); n.add_argument("--owner", required=True)
    n.add_argument("--priority", type=int, default=3); n.add_argument("--title"); n.add_argument("--tier", default="B"); n.add_argument("--due"); n.add_argument("--persuasion", default="n/a"); n.add_argument("--source", default="agent", choices=["agent", "meeting"])
    m = sp.add_parser("move"); m.add_argument("id"); m.add_argument("to"); m.add_argument("--reason")
    h = sp.add_parser("history"); h.add_argument("id"); h.add_argument("--agent", required=True); h.add_argument("--model", required=True)
    h.add_argument("--action", required=True); h.add_argument("--notes"); h.add_argument("--sources"); h.add_argument("--cost", type=float, default=0.0)
    q = sp.add_parser("qa-verdict"); q.add_argument("id"); [q.add_argument(f"--{k}", required=True, choices=["pass", "fail"]) for k in ("fact", "claims", "checks")]; q.add_argument("--notes")
    ps = sp.add_parser("persuasion"); ps.add_argument("id"); ps.add_argument("verdict", choices=["pass", "revise"])
    v = sp.add_parser("validate"); v.add_argument("id"); sp.add_parser("list")
    a = ap.parse_args(argv)
    try:
        r = {"new": new, "move": move, "history": history, "qa-verdict": qa_verdict, "persuasion": persuasion, "validate": validate, "list": list_}[a.cmd](a)
        return r or 0
    except BoardError as e:
        print(f"BOARD ERROR: {e}", file=sys.stderr); return 1

if __name__ == "__main__":
    sys.exit(main())
