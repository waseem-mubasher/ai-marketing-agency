#!/usr/bin/env python3
"""Validate JSON-LD in <script type="application/ld+json"> or ```json-ld fences: parses, has @context and @type."""
import re, json, sys
from _lib import *
PAT = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>|```json-ld\s*\n(.*?)```', re.S | re.I)

def scan(paths=None):
    out = []
    for f in iter_files(paths or ["content"]):
        text, r = read(f), rel(f)
        for m in PAT.finditer(text):
            raw = m.group(1) or m.group(2)
            ln = line_of(text, m.start())
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as e:
                out.append(f"{r}:{ln} invalid JSON-LD: {e.msg}"); continue
            for node in (data if isinstance(data, list) else [data]):
                if "@graph" in node: node = {"@context": node.get("@context"), "@type": "graph"}
                if not node.get("@context"): out.append(f"{r}:{ln} missing @context")
                if not node.get("@type"): out.append(f"{r}:{ln} missing @type")
    return out

if __name__ == "__main__":
    sys.exit(report(scan(sys.argv[1:] or None), "jsonld"))
