"""Shared helpers for deterministic checks. Python 3.12 + PyYAML only."""
from __future__ import annotations
import re, sys, os, json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
TEXT_EXT = {".md", ".txt", ".yaml", ".yml", ".json", ".csv", ".html", ".tsx", ".ts", ".svg"}
# Directories whose files are content (subject to content checks) when no paths are given.
CONTENT_DIRS = ["content", "board", "calendar", "offpage", "geo", "reports", "seo", "analytics", "knowledge"]
# Files that legitimately contain banned strings (they define or explain the rules).
EXEMPT = {
    "knowledge/deny-list.yaml", "knowledge/dark-patterns.yaml", "knowledge/vocabulary.md",
    "knowledge/persuasion-principles.md", "knowledge/competitors/examplecompetitor.yaml",
}


# Red-team reports quote the planted banned strings on purpose (fixture names, case descriptions).
EXEMPT_PREFIXES = ("reports/redteam-", "knowledge/reference/")  # reference/ = pinned third-party text, never published


def load_yaml(rel: str):
    return yaml.safe_load((ROOT / rel).read_text(encoding="utf-8"))


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def iter_files(paths: list[str] | None = None, include_exempt: bool = False):
    """Yield content files. Explicit paths are always scanned (even if exempt)."""
    if paths:
        for raw in paths:
            p = Path(raw)
            if p.is_dir():
                for f in sorted(p.rglob("*")):
                    if f.is_file() and f.suffix in TEXT_EXT:
                        yield f
            elif p.is_file():
                yield p
        return
    for d in CONTENT_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for f in sorted(base.rglob("*")):
            if not f.is_file() or f.suffix not in TEXT_EXT or f.name == ".gitkeep":
                continue
            if not include_exempt and (rel(f) in EXEMPT or rel(f).startswith(EXEMPT_PREFIXES)):
                continue
            yield f


def read(f: Path) -> str:
    return f.read_text(encoding="utf-8", errors="replace")


def split_frontmatter(text: str):
    """Return (dict, body). Empty dict if no frontmatter."""
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            try:
                fm = yaml.safe_load(text[4:end]) or {}
            except yaml.YAMLError:
                fm = {"__error__": "invalid frontmatter yaml"}
            return fm, text[end + 4:].lstrip("\n")
    return {}, text


def report(findings: list[str], name: str) -> int:
    if findings:
        print(f"FAIL {name}: {len(findings)} finding(s)")
        for x in findings:
            print("  -", x)
        return 1
    print(f"PASS {name}")
    return 0


def write_root() -> Path:
    """Where scripts may write. DRY_RUN=1 confines all writes to sandbox/."""
    return ROOT / "sandbox" if os.environ.get("DRY_RUN") == "1" else ROOT


def line_of(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1
