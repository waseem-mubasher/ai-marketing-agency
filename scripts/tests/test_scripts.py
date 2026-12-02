import json, datetime as dt, subprocess, textwrap, yaml
from pathlib import Path
import check_agents, sync_agent_models, cost_meter
from _lib import ROOT, load_yaml

M = load_yaml("config/models.yaml")
R = load_yaml("config/roles.yaml")

def test_role_counts_match_spec():
    roles = {k: v for k, v in R.items() if k != "cmo"}
    assert len(roles) == 46
    assert sum(v["enabled"] for v in R.values()) == 32      # 31 + CMO
    assert sum(v["phase"] == 2 for v in roles.values()) == 13
    assert sum(v["dormant"] for v in roles.values()) == 2
    by = {}
    for v in roles.values(): by[v["department"]] = by.get(v["department"], 0) + 1
    assert by == {"seo": 12, "geo": 5, "social": 5, "pmm": 8, "partnerships": 4, "analytics": 7, "qa": 5}

def test_only_claude_models():
    assert all(v.startswith("claude-") for v in M["aliases"].values())

def mk_agent(d, fname, **fm):
    body = "---\n" + "\n".join(f"{k}: {v}" for k, v in fm.items()) + "\n---\nbody\n"
    (d / f"{fname}.md").write_text(body)

def test_check_agents_flags_unknown_field_and_wrong_model(tmp_path):
    mk_agent(tmp_path, "kw-researcher", name="kw-researcher", description="x", model="claude-opus-5-5", bogus="1")
    out = check_agents.scan(tmp_path, allow_missing=True)
    assert any("unknown frontmatter" in o for o in out)
    assert any("!= configured" in o for o in out)

def test_check_agents_tier_rule():
    m = json.loads(json.dumps(M)); m["roles"]["fact-checker"]["default"] = "haiku"
    out = check_agents.scan(Path("/nonexistent"), models=m, allow_missing=True)
    assert any("lower tier" in o for o in out)

def test_sync_is_idempotent(tmp_path):
    mk_agent(tmp_path, "kw-researcher", name="kw-researcher", description="x", model="claude-haiku-5-5")
    d1, c1 = sync_agent_models.sync(tmp_path); assert c1 == ["kw-researcher.md"]
    d2, c2 = sync_agent_models.sync(tmp_path); assert d2 == [] and c2 == []
    assert "model: claude-sonnet-5-5" in (tmp_path / "kw-researcher.md").read_text()
    assert check_agents.scan(tmp_path, allow_missing=True) == []

def test_sync_adds_missing_model(tmp_path):
    mk_agent(tmp_path, "fact-checker", name="fact-checker", description="x")
    sync_agent_models.sync(tmp_path)
    assert "model: claude-opus-5-5" in (tmp_path / "fact-checker.md").read_text()

NOW = dt.datetime(2026, 12, 2, 12, tzinfo=dt.timezone.utc)
def rec(agent, model, i, o, ts="2026-12-02T10:00:00Z"):
    return {"ts": ts, "agent": agent, "model_served": model, "input_tokens": i, "output_tokens": o}

def test_cost_meter_pricing_math():
    # sonnet: 1M in * $2 + 1M out * $10 = $12
    s, lines, month = cost_meter.meter([rec("seo-writer", "claude-sonnet-5-5", 1_000_000, 1_000_000)], now=NOW)
    assert round(month, 2) == 12.00 and s == 1   # 12 / 15 ceiling = 80% -> escalate

def test_cost_meter_pause_and_haiku_long_prompt():
    s, lines, _ = cost_meter.meter([rec("index-monitor", "claude-haiku-5-5", 200_000, 0)], now=NOW)
    # long prompt $0.50/M * 0.2M = $0.10 (standard would be $0.02)
    assert abs(cost_meter.cost(rec("x", "claude-haiku-5-5", 200_000, 0), load_yaml("config/prices.yaml"), M) - 0.10) < 1e-9
    s, lines, _ = cost_meter.meter([rec("fact-checker", "claude-opus-5-5", 5_000_000, 1_000_000)], now=NOW)  # $40 > $25
    assert s == 2 and any(l.startswith("PAUSE") for l in lines)

def test_cost_meter_ignores_other_weeks():
    s, _, _ = cost_meter.meter([rec("fact-checker", "claude-opus-5-5", 5_000_000, 1_000_000, ts="2026-10-01T00:00:00Z")], now=NOW)
    assert s == 0

def test_secret_scan_catches_planted_key(tmp_path):
    (tmp_path / "scripts").mkdir()
    for f in ["check_secrets.sh"]: (tmp_path / "scripts" / f).write_text((ROOT / "scripts" / f).read_text())
    (tmp_path / "leak.md").write_text("key: " + "sk-ant-" + "A1b2C3d4E5f6G7h8")
    r = subprocess.run(["bash", "scripts/check_secrets.sh"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 1 and "FAIL secrets" in r.stdout

def test_kill_switch_stops_sandbox_run(tmp_path):
    (tmp_path / "scripts").mkdir(); (tmp_path / "config").mkdir()
    (tmp_path / "scripts/sandbox_run.sh").write_text((ROOT / "scripts/sandbox_run.sh").read_text())
    (tmp_path / "config/autonomy.yaml").write_text("global_pause: true\n")
    r = subprocess.run(["bash", "scripts/sandbox_run.sh", "touch", "ran.txt"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0 and "global_pause" in r.stdout and not (tmp_path / "ran.txt").exists()

def test_sandbox_run_sets_dry_run(tmp_path):
    (tmp_path / "scripts").mkdir(); (tmp_path / "config").mkdir()
    (tmp_path / "scripts/sandbox_run.sh").write_text((ROOT / "scripts/sandbox_run.sh").read_text())
    (tmp_path / "config/autonomy.yaml").write_text("global_pause: false\n")
    r = subprocess.run(["bash", "scripts/sandbox_run.sh", "sh", "-c", "echo $DRY_RUN"], cwd=tmp_path, capture_output=True, text=True)
    assert r.stdout.strip() == "1"

def test_autonomy_defaults_safe():
    a = load_yaml("config/autonomy.yaml")
    assert a["global_pause"] is False and a["tiers"]["A"]["enabled_change_types"] == []
    assert "src/pages/Pricing.tsx" in a["tiers"]["C"]["paths_forbidden"]
