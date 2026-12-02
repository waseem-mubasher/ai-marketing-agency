#!/usr/bin/env python3
"""Claude Code hook: append one JSON line per event to runs/YYYY/MM/DD/<session>.jsonl.
Registered for PostToolUse, SubagentStop and Stop in .claude/settings.json. Reads the hook JSON on stdin.
Records the model that ACTUALLY served (message.model from the transcript), never the configured one, plus token usage
(fields consumed by scripts/cost_meter.py). Never records tool inputs/outputs, tokens, or secrets; file paths only.
Event/field names are tolerant: this has been tested with synthetic payloads, NOT yet against a live Claude Code run (Session 3 verifies)."""
import datetime as dt, json, os, sys
from pathlib import Path
from _lib import write_root

def last_assistant(path):
    """(model, usage) of the last assistant message in a JSONL transcript, tolerant of shape."""
    model, usage = None, {}
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            try: e = json.loads(line)
            except json.JSONDecodeError: continue
            m = e.get("message") if isinstance(e, dict) else None
            if isinstance(m, dict) and m.get("role") == "assistant" and m.get("model"):
                model, usage = m["model"], m.get("usage") or {}
    except OSError:
        pass
    return model, usage

def build(ev, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    tp = ev.get("agent_transcript_path") or ev.get("transcript_path")
    model, usage = last_assistant(tp) if tp else (None, {})
    ti = ev.get("tool_input") if isinstance(ev.get("tool_input"), dict) else {}
    agent = ev.get("agent_type") or ev.get("subagent_type") or ti.get("subagent_type") or os.environ.get("GROWTH_AGENT") or "main"
    rec = {"ts": now.isoformat(timespec="seconds"), "session": ev.get("session_id", "unknown"), "event": ev.get("hook_event_name", "?"),
           "command": os.environ.get("GROWTH_COMMAND"), "agent": agent, "model_served": model, "tool": ev.get("tool_name"),
           "file": ti.get("file_path"), "dry_run": os.environ.get("DRY_RUN") == "1",
           "input_tokens": usage.get("input_tokens", 0), "output_tokens": usage.get("output_tokens", 0),
           "cache_read": usage.get("cache_read_input_tokens", 0), "cache_write_5m": usage.get("cache_creation_input_tokens", 0)}
    return rec

def main():
    try: ev = json.load(sys.stdin)
    except Exception: return 0
    rec = build(ev); d = write_root() / "runs" / rec["ts"][:4] / rec["ts"][5:7] / rec["ts"][8:10]
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{rec['session']}.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(rec) + "\n")
    return 0   # a logging hook must never block the run

if __name__ == "__main__":
    sys.exit(main())
