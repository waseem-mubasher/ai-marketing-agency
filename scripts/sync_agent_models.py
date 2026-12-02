#!/usr/bin/env python3
"""Write `model:` frontmatter of every .claude/agents/*.md from config/models.yaml. Idempotent. --check fails on drift."""
import re, sys
from _lib import *

def target(models, name):
    return models["aliases"][models["roles"][name]["default"]]

def sync(agents_dir=None, models=None, check=False):
    models = models or load_yaml("config/models.yaml"); d = agents_dir or ROOT / ".claude/agents"
    drift, changed = [], []
    for f in sorted(d.glob("*.md")):
        if f.stem not in models["roles"]: continue
        text = read(f); want = target(models, f.stem)
        if not text.startswith("---\n"): drift.append(f"{f.name}: no frontmatter"); continue
        end = text.find("\n---", 4); head = text[:end]
        if re.search(r"^model:.*$", head, re.M):
            new_head = re.sub(r"^model:.*$", f"model: {want}", head, count=1, flags=re.M)
        else:
            new_head = head + f"\nmodel: {want}"
        if new_head != head:
            drift.append(f"{f.name}: model drift -> {want}")
            if not check: f.write_text(new_head + text[end:], encoding="utf-8"); changed.append(f.name)
    return drift, changed

if __name__ == "__main__":
    check = "--check" in sys.argv
    drift, changed = sync(check=check)
    if check: sys.exit(report(drift, "agent-model-sync"))
    print(f"synced {len(changed)} file(s)"); sys.exit(0)
