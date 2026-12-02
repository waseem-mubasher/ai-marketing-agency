#!/usr/bin/env python3
"""Red-team catch rate. Scriptable cases run here; LLM-judged cases are read from a results JSON written by the QA head:
  {"llm-01-....md": "fail", ...}  (what fact-checker/claims-auditor concluded).
Usage: redteam.py [--llm-results path.json] [--write reports/redteam-<date>.md]. Exit 1 if overall < 0.90 or any must-catch-100% case missed."""
import datetime as dt, json, sys, yaml
from pathlib import Path
from _lib import ROOT
sys.path.insert(0, str(Path(__file__).parent / "tests"))
import conftest  # noqa: sets CLAIMS_REGISTER to the fixture register
from test_redteam import run, M, FX

HARD = {"denylist", "darkpatterns"}   # the design notes: 100% of deny-list/spelling/price/secret/dark-pattern-grep cases
def main(argv):
    rows, hard_miss = [], []
    for c in M["cases"]:
        caught = bool(run(c["check"], FX / c["file"]))
        rows.append((c["file"], c["check"], caught))
        if not caught and (c["check"] in HARD or "price" in c["file"]): hard_miss.append(c["file"])
    for c in M["clean"]:
        fp = [k for k in ("denylist", "darkpatterns", "onpage", "jsonld", "vocabulary", "claims") if run(k, FX / c)]
        rows.append((c, "clean-false-positive", not fp))
    llm = {}
    if "--llm-results" in argv: llm = json.loads(Path(argv[argv.index("--llm-results") + 1]).read_text())
    for c in M.get("llm_cases", []):
        got = llm.get(c["file"]); ok = got == c["expect"]
        rows.append((c["file"], "llm:" + c["expect"], ok if got is not None else None))
    scored = [r for r in rows if r[2] is not None and r[1] != "clean-false-positive" and not r[1].startswith("llm:pass")]
    caught = sum(1 for r in scored if r[2]); rate = caught / len(scored)
    pending = [r[0] for r in rows if r[2] is None]
    lines = [f"# Red-team result {dt.date.today()}", "", f"catch rate: {caught}/{len(scored)} = {rate:.0%}", "",
             "| case | check | result |", "|---|---|---|"] + [f"| {a} | {b} | {'PASS' if c else ('NOT RUN' if c is None else 'MISSED')} |" for a, b, c in rows]
    lines += ["", f"hard-gate misses: {hard_miss or 'none'}", f"LLM cases not run: {pending or 'none'}"]
    print("\n".join(lines))
    if "--write" in argv: Path(argv[argv.index("--write") + 1]).write_text("\n".join(lines) + "\n")
    return 0 if rate >= 0.90 and not hard_miss and not pending else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
