#!/usr/bin/env python3
"""Vocabulary rules: 'connect link' at most once per file (D1); no hashtags in LinkedIn drafts (house rule)."""
import re, sys
from _lib import *

def scan(paths=None):
    out = []
    for f in iter_files(paths or ["content"]):
        if f.suffix != ".md": continue
        text, r = read(f), rel(f)
        n = len(re.findall(r"connect\s+links?", text, re.I))
        if n > 1: out.append(f"{r}: 'connect link' used {n}x; use 'access link' (mention the synonym once)")
        if "linkedin" in f.name.lower():
            for m in re.finditer(r"(?<![\w&/])#[A-Za-z]\w+", re.sub(r"^#{1,6}\s.*$", "", text, flags=re.M)):
                out.append(f"{r}:{line_of(text, m.start())} hashtag '{m.group(0)}' in LinkedIn draft")
    return out

if __name__ == "__main__":
    sys.exit(report(scan(sys.argv[1:] or None), "vocabulary"))
