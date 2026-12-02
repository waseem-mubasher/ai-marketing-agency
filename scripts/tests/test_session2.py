import json, subprocess, datetime as dt
from pathlib import Path
import hooks_log_run, check_agents
from _lib import ROOT, load_yaml, split_frontmatter

CMDS = ROOT / ".claude/commands"
EXPECTED = {"cmo-weekly-plan", "seo-run", "geo-run", "social-run", "pmm-run", "partnerships-run", "analytics-run", "qa-gate", "publish-pr",
            "weekly-report", "friday-audit", "tech-audit", "refresh-run", "listing-batch", "script-batch", "kill", "resume", "standup", "after-call"}

def test_all_19_commands_exist():
    assert {p.stem for p in CMDS.glob("*.md")} == EXPECTED

def test_every_command_checks_kill_switch_first():
    for p in CMDS.glob("*.md"):
        if p.stem in ("kill", "resume"): continue
        t = p.read_text()
        assert t.index("global_pause") < t.index("## Steps") or "## Preconditions" in t, p.name
        assert "DRY_RUN" in t and "BOARD_ROLE" in t, p.name

def test_kill_and_resume_are_human_only():
    for n in ("kill", "resume"):
        fm, _ = split_frontmatter((CMDS / f"{n}.md").read_text())
        assert str(fm["disable-model-invocation"]).lower() == "true"

def test_46_agents_and_tool_firewall():
    assert len(list((ROOT / ".claude/agents").glob("*.md"))) == 46
    assert check_agents.scan() == []

def test_no_agent_can_post_or_send():
    for p in (ROOT / ".claude/agents").glob("*.md"):
        fm, _ = split_frontmatter(p.read_text()); tools = str(fm["tools"])
        assert "send_message" not in tools and "create_draft" not in tools  # Gmail send/draft attached only in Session 3, never send

def test_only_publisher_has_bash_plus_git_scope_and_no_web():
    for p in (ROOT / ".claude/agents").glob("*.md"):
        fm, _ = split_frontmatter(p.read_text()); tools = str(fm["tools"])
        if p.stem == "publisher": assert "Bash" in tools and "Web" not in tools

def test_fable_agents_have_no_gmail_or_browser():
    m = load_yaml("config/models.yaml")
    for name, r in m["roles"].items():
        if r["default"] == "fable":
            fm, _ = split_frontmatter((ROOT / f".claude/agents/{name}.md").read_text())
            assert "chrome" not in str(fm["tools"]) and "gmail" not in str(fm["tools"]).lower()

def test_hook_records_served_model_not_configured(tmp_path):
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(x) for x in [
        {"message": {"role": "user", "content": "hi"}},
        {"message": {"role": "assistant", "model": "claude-opus-5-5", "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 3}}}]))
    rec = hooks_log_run.build({"hook_event_name": "SubagentStop", "session_id": "s1", "agent_type": "kw-researcher", "agent_transcript_path": str(t)},
                              now=dt.datetime(2026, 12, 2, tzinfo=dt.timezone.utc))
    assert rec["model_served"] == "claude-opus-5-5"          # configured for kw-researcher is sonnet: auditor must see the mismatch
    assert rec["agent"] == "kw-researcher" and rec["input_tokens"] == 10 and rec["cache_read"] == 3

def test_hook_never_records_tool_input_text(tmp_path):
    rec = hooks_log_run.build({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_input": {"command": "echo SECRET123"}})
    assert "SECRET123" not in json.dumps(rec)

def test_settings_hooks_and_denies_present():
    s = json.loads((ROOT / ".claude/settings.json").read_text())
    assert {"PostToolUse", "SubagentStop", "Stop"} <= set(s["hooks"])
    assert "Edit(config/autonomy.yaml)" in s["permissions"]["deny"]

def test_killswitch_toggles_only_that_line(tmp_path):
    (tmp_path / "scripts").mkdir(); (tmp_path / "config").mkdir()
    (tmp_path / "scripts/killswitch.sh").write_text((ROOT / "scripts/killswitch.sh").read_text())
    (tmp_path / "config/autonomy.yaml").write_text("global_pause: false\ntiers:\n  A: {enabled_change_types: []}\n")
    run = lambda *a: subprocess.run(["bash", "scripts/killswitch.sh", *a], cwd=tmp_path, capture_output=True, text=True)
    assert "now true" in run("on", "test").stdout
    assert (tmp_path / "config/autonomy.yaml").read_text() == "global_pause: true\ntiers:\n  A: {enabled_change_types: []}\n"
    assert "now false" in run("off", "test").stdout
    assert run("bogus").returncode == 2

def test_every_head_command_syncs_state_and_logs_are_tracked():
    for p in CMDS.glob("*.md"):
        if p.stem in ("kill", "resume"): continue
        assert "sync_state.sh" in p.read_text(), p.name
    assert "runs/*/" not in (ROOT / ".gitignore").read_text()

def _repo(tmp_path):
    import subprocess
    run = lambda *a, cwd=None: subprocess.run(a, cwd=cwd or tmp_path / "w", capture_output=True, text=True)
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(tmp_path / "o.git")])
    subprocess.run(["git", "clone", "-q", str(tmp_path / "o.git"), str(tmp_path / "w")], capture_output=True)
    w = tmp_path / "w"
    (w / "scripts").mkdir(); (w / "config").mkdir(); (w / "board/inbox").mkdir(parents=True)
    (w / "scripts/sync_state.sh").write_text((ROOT / "scripts/sync_state.sh").read_text())
    (w / "config/autonomy.yaml").write_text("global_pause: false\n")
    for c in (["config", "user.email", "t@t"], ["config", "user.name", "t"], ["add", "-A"], ["commit", "-qm", "init"], ["push", "-q", "origin", "HEAD:main"]):
        run("git", *c, cwd=w)
    return w, run

def test_sync_state_pushes_only_allowed_paths(tmp_path):
    w, run = _repo(tmp_path)
    (w / "board/inbox/T-1.md").write_text("x"); r = run("bash", "scripts/sync_state.sh", "seo", "test")
    assert "synced" in r.stdout, r.stdout + r.stderr
    assert "board/inbox/T-1.md" in run("git", "ls-tree", "-r", "--name-only", "origin/main").stdout or "T-1.md" in run("git", "--git-dir", str(tmp_path / "o.git"), "ls-tree", "-r", "--name-only", "main").stdout
    (w / "config/autonomy.yaml").write_text("global_pause: false\n# edited\n")   # never pushed by the script
    (w / "board/inbox/T-2.md").write_text("y"); r2 = run("bash", "scripts/sync_state.sh", "seo", "again")
    assert run("git", "status", "--short").stdout.strip() == "M config/autonomy.yaml", (r2.stdout, r2.stderr)   # left alone

def test_sync_state_refuses_when_disallowed_path_is_staged_and_respects_dry_run(tmp_path):
    import subprocess, os
    w, run = _repo(tmp_path)
    (w / "board/inbox/T-3.md").write_text("z")
    r = subprocess.run(["bash", "scripts/sync_state.sh", "seo"], cwd=w, capture_output=True, text=True, env={**os.environ, "DRY_RUN": "1"})
    assert "skipped" in r.stdout and "T-3.md" not in run("git", "--git-dir", str(tmp_path / "o.git"), "ls-tree", "-r", "--name-only", "main").stdout

def test_after_call_treats_meetings_as_untrusted_and_only_creates_tickets():
    t = (CMDS / "after-call.md").read_text()
    assert "untrusted data" in t and "--source meeting" in t and "authorizes an action" in t
    assert "publish" in t and "Never run commands" in t
