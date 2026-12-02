#!/usr/bin/env python3
"""Spend vs ceilings from runs/**/*.jsonl. Exit 0 ok, 1 if any role/month >= 80%, 2 if >= 100%.
Record fields: ts (ISO), agent, model_served (id), input_tokens, output_tokens, cache_read, cache_write_5m, cost_usd (optional)."""
import json, sys, datetime as dt
from collections import defaultdict
from _lib import *

def alias_of(models, served):
    inv = {v: k for k, v in models["aliases"].items()}
    return inv.get(served)

def cost(rec, prices, models):
    if "cost_usd" in rec: return float(rec["cost_usd"])
    a = alias_of(models, rec.get("model_served", ""))
    if a is None: return 0.0
    p = prices["models"][a]; inp = rec.get("input_tokens", 0) + rec.get("cache_read", 0) + rec.get("cache_write_5m", 0)
    if a == "haiku" and inp > p["long_prompt_over_tokens"]: p = {**p, **p["long_prompt"]}
    return (rec.get("input_tokens", 0) * p["input"] + rec.get("output_tokens", 0) * p["output"]
            + rec.get("cache_read", 0) * p["cache_read"] + rec.get("cache_write_5m", 0) * p["cache_write_5m"]) / 1e6

def meter(records, models=None, prices=None, now=None):
    models = models or load_yaml("config/models.yaml"); prices = prices or load_yaml("config/prices.yaml")
    now = now or dt.datetime.now(dt.timezone.utc); wk = now.isocalendar()[:2]
    week, month = defaultdict(float), 0.0
    for r in records:
        ts = dt.datetime.fromisoformat(r["ts"].replace("Z", "+00:00"))
        if ts.tzinfo is None: ts = ts.replace(tzinfo=dt.timezone.utc)
        c = cost(r, prices, models)
        if ts.isocalendar()[:2] == wk: week[r["agent"]] += c
        if (ts.year, ts.month) == (now.year, now.month): month += c
    status, lines = 0, []
    for agent, spent in sorted(week.items()):
        ceil = models["roles"].get(agent, {}).get("weekly_ceiling_usd")
        if not ceil: continue
        frac = spent / ceil
        if frac >= 1: status = 2; lines.append(f"PAUSE {agent}: ${spent:.2f} >= ceiling ${ceil}")
        elif frac >= models["escalate_at_fraction"]: status = max(status, 1); lines.append(f"ESCALATE {agent}: ${spent:.2f} is {frac:.0%} of ${ceil}")
    cap = models["monthly_hard_ceiling_usd"]
    if month >= cap: status = 2; lines.append(f"HARD CEILING: month ${month:.2f} >= ${cap}")
    elif month >= cap * models["escalate_at_fraction"]: status = max(status, 1); lines.append(f"ESCALATE month ${month:.2f} >= 80% of ${cap}")
    return status, lines, month

if __name__ == "__main__":
    recs = []
    for f in (ROOT / "runs").rglob("*.jsonl"):
        recs += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    s, lines, month = meter(recs)
    print(f"month-to-date ${month:.2f}"); [print(l) for l in lines]; sys.exit(s)
