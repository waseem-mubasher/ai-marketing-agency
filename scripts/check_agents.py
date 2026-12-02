#!/usr/bin/env python3
"""Validate .claude/agents/*.md against config: frontmatter allowlist, model == models.yaml, known role, checker tier rule."""
import sys
from _lib import *
ALLOWED = {"name", "description", "tools", "model", "maxTurns", "disallowedTools", "color"}

def tier(models, alias): return models["tier_order"].index(alias)

def scan(agents_dir=None, models=None, roles=None, allow_missing=False):
    models = models or load_yaml("config/models.yaml"); roles = roles or load_yaml("config/roles.yaml")
    d = agents_dir or ROOT / ".claude/agents"; out = []
    ids = {k for k in roles if k != "cmo"}
    found = {}
    for f in sorted(d.glob("*.md")):
        fm, _ = split_frontmatter(read(f)); name = f.stem; found[name] = fm
        if name not in roles: out.append(f"{f.name}: not in roles.yaml"); continue
        bad = set(fm) - ALLOWED
        if bad: out.append(f"{f.name}: unknown frontmatter fields {sorted(bad)} (silently ignored by Claude Code)")
        if fm.get("name") != name: out.append(f"{f.name}: name '{fm.get('name')}' != filename")
        want = models["aliases"][models["roles"][name]["default"]]
        if fm.get("model") != want: out.append(f"{f.name}: model '{fm.get('model')}' != configured '{want}' (run sync_agent_models.py)")
    # Prompt-injection firewall (the design notes/14): untrusted-text readers get no write/shell tools; Fable never sees Gmail/Chrome.
    for name, fm in found.items():
        tools = {t.strip() for t in str(fm.get("tools", "")).split(",") if t.strip()}
        untrusted = {t for t in tools if t in ("WebSearch", "WebFetch") or t.startswith("mcp__claude-in-chrome__")}
        if untrusted and tools & {"Write", "Edit", "Bash", "NotebookEdit"}:
            out.append(f"{name}.md: reads untrusted content ({sorted(untrusted)[0]}) but has write/shell tools")
        if "Bash" in tools and any(t.startswith("mcp__claude-in-chrome__") for t in tools):
            out.append(f"{name}.md: browser + Bash is forbidden")
        if name in models["roles"] and models["roles"][name]["default"] == "fable" or fm.get("model") == models["aliases"]["fable"]:
            if any("gmail" in t.lower() or t.startswith("mcp__claude-in-chrome__") for t in tools):
                out.append(f"{name}.md: Fable-tier agent must not have Gmail/Chrome tools")
    total = sum(len(str(fm.get("description", ""))) for fm in found.values())
    if total > 40000: out.append(f"agent descriptions total {total} chars (keep under ~15k tokens)")
    if not allow_missing:
        for i in sorted(ids - set(found)): out.append(f"missing agent file for role '{i}'")
    # tier rule: checker default tier >= highest author default tier
    top_author = max(tier(models, models["roles"][a]["default"]) for a in models["author_roles"])
    for chk, mn in models["checker_roles"].items():
        t = tier(models, models["roles"][chk]["default"])
        if t < top_author: out.append(f"checker {chk} ({models['roles'][chk]['default']}) is a lower tier than an author role")
        if t < tier(models, mn): out.append(f"checker {chk} below its minimum tier {mn}")
    for a in models["author_roles"]:
        if a not in models["roles"]: out.append(f"author role {a} missing from models.yaml")
    for r in ids:
        if r not in models["roles"]: out.append(f"role {r} missing from models.yaml")
    return out

if __name__ == "__main__":
    sys.exit(report(scan(allow_missing="--allow-missing" in sys.argv), "agents"))
