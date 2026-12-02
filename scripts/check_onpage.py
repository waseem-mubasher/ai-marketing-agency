#!/usr/bin/env python3
"""On-page checks for markdown pages with frontmatter (title, description): lengths, one H1, heading order."""
import re, sys
from _lib import *

def scan(paths=None):
    cfg = load_yaml("config/scoring.yaml")["onpage"]
    files = [f for f in iter_files(paths or ["content/pages"]) if f.suffix == ".md"]
    out = []
    for f in files:
        fm, body = split_frontmatter(read(f)); r = rel(f)
        if not fm:
            continue
        t, d = str(fm.get("title", "")), str(fm.get("description", ""))
        if not t: out.append(f"{r}: missing title")
        elif len(t) > cfg["title_max_chars"]: out.append(f"{r}: title {len(t)} chars > {cfg['title_max_chars']}")
        if not d: out.append(f"{r}: missing description")
        elif not cfg["meta_description_min"] <= len(d) <= cfg["meta_description_max"]:
            out.append(f"{r}: description {len(d)} chars outside {cfg['meta_description_min']}-{cfg['meta_description_max']}")
        heads = [(len(m.group(1)), m.group(2)) for m in re.finditer(r"^(#{1,6})\s+(.+)$", body, re.M)]
        h1 = [h for h in heads if h[0] == 1]
        if len(h1) != cfg["h1_count"]: out.append(f"{r}: {len(h1)} H1 (need {cfg['h1_count']})")
        prev = 0
        for lvl, txt in heads:
            if prev and lvl > prev + 1: out.append(f"{r}: heading jumps H{prev}->H{lvl} at '{txt[:40]}'")
            prev = lvl
    return out

if __name__ == "__main__":
    sys.exit(report(scan(sys.argv[1:] or None), "onpage"))
