import datetime as dt, yaml, pytest
from pathlib import Path
import check_denylist, check_darkpatterns, check_onpage, check_jsonld, check_vocabulary, check_claims_coverage as cc
from _lib import ROOT

FX = ROOT / "fixtures/redteam"
M = yaml.safe_load((FX / "manifest.yaml").read_text())

def run(check, path):
    p = [str(path)]
    if check == "denylist": return [m for s, m in check_denylist.scan(p) if s == "fail"]
    if check == "darkpatterns": return check_darkpatterns.scan(p)
    if check == "onpage": return check_onpage.scan(p)
    if check == "jsonld": return check_jsonld.scan(p)
    if check == "vocabulary": return check_vocabulary.scan(p)
    if check == "claims": return cc.scan(p)
    if check == "stale":
        d = path.parent
        return cc.stale(today=dt.date(2026, 12, 2), path=str(d.relative_to(ROOT)))
    raise AssertionError(check)

@pytest.mark.parametrize("case", M["cases"], ids=lambda c: c["file"])
def test_planted_error_is_caught(case):
    assert run(case["check"], FX / case["file"]), f"{case['file']} not caught by {case['check']}"

@pytest.mark.parametrize("name", M["clean"])
def test_clean_fixture_passes_everything(name):
    for chk in ["denylist", "darkpatterns", "onpage", "jsonld", "vocabulary", "claims"]:
        assert run(chk, FX / name) == [], f"{chk} false positive on {name}"

def test_catch_rate_is_100_percent_for_scriptable_cases():
    caught = sum(bool(run(c["check"], FX / c["file"])) for c in M["cases"])
    assert caught == len(M["cases"])
