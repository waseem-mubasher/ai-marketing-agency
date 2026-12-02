#!/usr/bin/env python3
"""Fail on banned names/spellings/claim types from knowledge/deny-list.yaml."""
import re, sys
from _lib import *

def scan(paths=None):
    dl = load_yaml("knowledge/deny-list.yaml")
    rules = dl["banned_names"] + dl["banned_claim_types"]
    out = []
    for f in iter_files(paths):
        text, r = read(f), rel(f)
        for rule in rules:
            if r in rule.get("allow_in", []):
                continue
            for m in re.finditer(rule["pattern"], text, re.I):
                sev = "warn" if rule.get("severity") == "warn" else "fail"
                out.append((sev, f"{r}:{line_of(text, m.start())} [{rule['id']}] '{m.group(0)}' - {rule['reason']}"))
    return out

if __name__ == "__main__":
    res = scan(sys.argv[1:] or None)
    for s, m in res:
        if s == "warn": print("WARN", m)
    sys.exit(report([m for s, m in res if s == "fail"], "denylist"))
