#!/usr/bin/env python3
"""Swap the example brand for yours. Usage: python3 scripts/rebrand.py "YourCompany" "yourcompany.com"
Rewrites content, config, agents, commands and skills. Deliberately leaves fixtures/, scripts/tests/,
knowledge/deny-list.yaml and knowledge/dark-patterns.yaml alone: edit those by hand so the planted-error
tests keep meaning what they say. Review `git diff` afterwards."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_PARTS = {".git", ".venv", "fixtures", "tests", "__pycache__", "sandbox"}
SKIP_FILES = {"deny-list.yaml", "dark-patterns.yaml", "rebrand.py", "LICENSE", "THIRD_PARTY_NOTICES.md"}
EXT = {".md", ".yaml", ".yml", ".json", ".txt", ".py", ".sh", ".html", ".csv"}

def main(name: str, domain: str) -> int:
    n = 0
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix not in EXT or p.name in SKIP_FILES: continue
        if SKIP_PARTS & set(p.relative_to(ROOT).parts): continue
        s = p.read_text(encoding="utf-8")
        t = s.replace("joiyn.ai", domain).replace("Joiyn", name)
        if t != s: p.write_text(t, encoding="utf-8"); n += 1
    print(f"rebranded {n} file(s) -> {name} / {domain}. Now edit knowledge/deny-list.yaml (brand misspellings) and the fixtures by hand.")
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
