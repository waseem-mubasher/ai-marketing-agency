#!/usr/bin/env python3
"""Fail on banned persuasion patterns from knowledge/dark-patterns.yaml."""
import re, sys
from _lib import *

def scan(paths=None):
    pats = load_yaml("knowledge/dark-patterns.yaml")["patterns"]
    out = []
    for f in iter_files(paths):
        text, r = read(f), rel(f)
        for p in pats:
            for m in re.finditer(p["pattern"], text, re.I):
                out.append(f"{r}:{line_of(text, m.start())} [{p['id']} {p['kind']}] '{m.group(0)[:60]}'")
    return out

if __name__ == "__main__":
    sys.exit(report(scan(sys.argv[1:] or None), "darkpatterns"))
