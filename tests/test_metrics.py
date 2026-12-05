import json

from tests.test_schema import board
from wishovid.metrics import clip_score, shots_to_score, summary


def test_clip_score():
    assert clip_score(0.31) == 31.0 and clip_score(-0.1) == 0.0


def test_finds_shots_and_full_characters_only(tmp_path):
    b = board()
    b["shots"][0]["partly_visible"] = ["Ana"]
    run = tmp_path / "runs" / "brief"
    (run / "free" / "refs").mkdir(parents=True)
    (run / "plan.json").write_text(json.dumps(b))
    (run / "free" / "shot-01.jpg").write_bytes(b"x")
    (run / "free" / "refs" / "Ana.jpg").write_bytes(b"x")
    rows = shots_to_score(tmp_path)
    assert [(r["side"], r["shot"]) for r in rows] == [("free", 1)]
    assert rows[0]["refs"] == []  # Ana is only partly visible


def test_summary_means():
    rows = [{"brief": "b", "side": "free", "clip_score": 30, "char_sim": 0.8},
            {"brief": "b", "side": "free", "clip_score": 20, "char_sim": ""}]
    assert summary(rows) == [{"brief": "b", "side": "free", "shots": 2, "clip_score": 25.0, "char_sim": 0.8}]
