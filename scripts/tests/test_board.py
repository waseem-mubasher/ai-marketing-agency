import pytest
import board
from board import BoardError

@pytest.fixture
def b(tmp_path, monkeypatch):
    for st in board.STATUSES: (tmp_path / st).mkdir()
    monkeypatch.setattr(board, "BOARD", lambda: tmp_path)
    monkeypatch.setattr(board, "paused", lambda: False)
    monkeypatch.setenv("BOARD_ROLE", "seo")
    return tmp_path

def mk(persuasion="n/a", dept="seo"):
    return board.main(["new", "--dept", dept, "--type", "page-new", "--owner", "seo-writer", "--persuasion", persuasion])

def set_body(b, tid, body, claims=("CL-001",)):
    p, st = board.find(tid); fm, _ = board.load(p); fm["claims"] = list(claims); board.save(p, fm, body)

def hist(tid, model="claude-sonnet-5-5"):
    return board.main(["history", tid, "--agent", "seo-writer", "--model", model, "--action", "draft_created"])

def advance(tid, upto):
    start = board.CHAIN.index(board.find(tid)[1]) + 1
    for st in board.CHAIN[start:board.CHAIN.index(upto) + 1]:
        role = "qa" if board.find(tid)[1] == "qa" else "seo"
        import os; os.environ["BOARD_ROLE"] = role
        assert board.main(["move", tid, st]) == 0, st
    import os; os.environ["BOARD_ROLE"] = "seo"

def test_new_ids_and_role_gate(b, monkeypatch, capsys):
    assert mk() == 0; assert "SEO-" in capsys.readouterr().out
    monkeypatch.setenv("BOARD_ROLE", "geo")
    assert mk(dept="seo") == 1                      # geo head cannot create an seo ticket
    monkeypatch.setenv("BOARD_ROLE", "cmo"); assert mk() == 0   # the CMO can

def test_cannot_reach_ready_without_history_qa_and_claims(b, capsys):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    set_body(b, tid, "Clients never share a password [CL-001].")
    advance(tid, "qa")
    import os; os.environ["BOARD_ROLE"] = "qa"
    assert board.main(["move", tid, "ready"]) == 1
    err = capsys.readouterr().err
    assert "empty history" in err and "qa.fact_check" in err and "missing QA verdict file" in err

def test_happy_path_to_ready(b, monkeypatch):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    set_body(b, tid, "Clients never share a password [CL-001].")
    assert hist(tid) == 0
    advance(tid, "qa")
    monkeypatch.setenv("BOARD_ROLE", "qa")
    assert board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"]) == 0
    assert board.main(["validate", tid]) == 0
    assert board.main(["move", tid, "ready"]) == 0

def test_history_requires_model_served(b, monkeypatch):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    set_body(b, tid, "Clients never share a password [CL-001].")
    hist(tid, model="")
    advance(tid, "qa"); monkeypatch.setenv("BOARD_ROLE", "qa")
    board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"])
    assert board.main(["validate", tid]) == 1

def test_unsupported_claim_blocks_ready(b, monkeypatch, capsys):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    set_body(b, tid, "Agencies save 12 clients a week [CL-099].")      # CL-099 does not exist
    hist(tid); advance(tid, "qa"); monkeypatch.setenv("BOARD_ROLE", "qa")
    board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"])
    assert board.main(["move", tid, "ready"]) == 1
    assert "CL-099" in capsys.readouterr().err

def test_persuasion_required(b, monkeypatch):
    mk(persuasion="required"); tid = next((b / "inbox").glob("*.md")).stem
    set_body(b, tid, "Clients never share a password [CL-001]."); hist(tid); advance(tid, "qa")
    monkeypatch.setenv("BOARD_ROLE", "qa")
    board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"])
    assert board.main(["validate", tid]) == 1
    monkeypatch.setenv("BOARD_ROLE", "pmm"); assert board.main(["persuasion", tid, "pass"]) == 0
    monkeypatch.setenv("BOARD_ROLE", "qa"); assert board.main(["validate", tid]) == 0

def test_departments_cannot_write_qa_verdicts(b, monkeypatch):
    mk(); tid = next((b / "inbox").glob("*.md")).stem; advance(tid, "qa")
    monkeypatch.setenv("BOARD_ROLE", "seo")
    assert board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"]) == 1
    assert board.main(["move", tid, "ready"]) == 1         # dept cannot move a ticket sitting in qa

def test_no_backward_or_skipping_moves_and_qa_loop_cap(b, monkeypatch):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    assert board.main(["move", tid, "draft"]) == 0         # early stages may be skipped
    assert board.main(["move", tid, "research"]) == 1      # backward
    assert board.main(["move", tid, "qa"]) == 1            # skip edit
    advance(tid, "qa")
    for i in range(2):
        monkeypatch.setenv("BOARD_ROLE", "qa"); assert board.main(["move", tid, "draft"]) == 0
        monkeypatch.setenv("BOARD_ROLE", "seo"); assert board.main(["move", tid, "edit"]) == 0
        assert board.main(["move", tid, "qa"]) == 0
    monkeypatch.setenv("BOARD_ROLE", "qa"); assert board.main(["move", tid, "draft"]) == 1   # third loop-back: escalate

def test_wip_limit_draft_plus_edit(b):
    ids = []
    for _ in range(6):
        mk(); ids.append(sorted((b / "inbox").glob("*.md"))[-1].stem)
        # each created ticket sits in inbox until moved
    ok = [board.main(["move", i, "draft"]) for i in ids]
    assert ok == [0, 0, 0, 0, 0, 1]

def test_kill_switch(b, monkeypatch):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    monkeypatch.setattr(board, "paused", lambda: True)
    assert mk() == 1 and board.main(["move", tid, "draft"]) == 1

def test_rejected_needs_reason(b):
    mk(); tid = next((b / "inbox").glob("*.md")).stem
    assert board.main(["move", tid, "rejected"]) == 1
    assert board.main(["move", tid, "rejected", "--reason", "duplicate"]) == 0

def test_new_ticket_after_a_qa_verdict_exists(b, monkeypatch):
    """Regression: next_id crashed on board/qa/<ID>.verdict.md once any verdict existed."""
    mk(); tid = next((b / "inbox").glob("*.md")).stem; advance(tid, "qa")
    monkeypatch.setenv("BOARD_ROLE", "qa")
    board.main(["qa-verdict", tid, "--fact", "pass", "--claims", "pass", "--checks", "pass"])
    assert (b / "qa" / f"{tid}.verdict.md").exists()
    monkeypatch.setenv("BOARD_ROLE", "seo")
    assert mk() == 0
    assert len(list(b.glob("*/*.md"))) >= 3 and sorted(p.stem for p in b.glob("inbox/*.md"))[-1].endswith("0002")
