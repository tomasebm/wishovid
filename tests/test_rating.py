import json
import random

from tests.test_schema import board
from wishovid.rating import page, pairs


def make_run(tmp_path, sides):
    run = tmp_path / "runs" / "brief"
    run.mkdir(parents=True)
    (run / "plan.json").write_text(json.dumps(board()))
    for side in sides:
        (run / side).mkdir()
        (run / side / "shot-01.jpg").write_bytes(b"x")


def test_pairs_need_both_sides(tmp_path):
    make_run(tmp_path, ["free"])
    assert pairs(tmp_path, random.Random(1)) == []


def test_pair_sides_and_paths(tmp_path):
    make_run(tmp_path, ["free", "paid"])
    [p] = pairs(tmp_path, random.Random(1))
    assert {p["left_side"], p["right_side"]} == {"free", "paid"}
    assert p["left"] == f"runs/brief/{p['left_side']}/shot-01.jpg" and p["id"] == "brief/1"


def test_page_escapes_script_end():
    assert "</script><" not in page([{"action": "</script><b>"}]).split("const PAIRS")[1].split("const KEY")[0]
