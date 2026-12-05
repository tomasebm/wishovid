from pathlib import Path

from tests.test_schema import board
from wishovid.brief import Brief
from wishovid.schema import Storyboard
from wishovid.shots import shot_prompt, shot_refs

BRIEF = Brief(title="T", look="35mm film", idea="x")
BOARD = Storyboard.model_validate(board())
SHOT = BOARD.shots[0]


def test_prompt_without_refs():
    p = shot_prompt(BRIEF, BOARD, SHOT, {})
    assert p.startswith("A wide shot on a 35 mm lens, eye-level camera.")
    assert "Ana: 60s, grey bun Wearing yellow raincoat" in p
    assert "Place: empty beach Light: overcast" in p
    assert "(image" not in p
    assert "No text" in p


def test_prompt_names_ref_images():
    refs = {"Ana": Path("ana.png"), "Beach": Path("beach.png")}
    p = shot_prompt(BRIEF, BOARD, SHOT, refs)
    assert "Ana (image 1):" in p and "Place (image 2):" in p


def test_refs_characters_first_and_max_four():
    shot = SHOT.model_copy(update={"characters": ["A", "B", "C", "D"]})
    refs = {n: Path(f"{n}.png") for n in ["A", "B", "C", "D", "Beach"]}
    assert shot_refs(BOARD, shot, refs) == [Path(f"{n}.png") for n in "ABCD"]


def test_asset_refs_finds_newest(tmp_path):
    from wishovid.shots import asset_refs
    plan = tmp_path / "plan.json"
    for f in ["characters/ana/sheet-v1-01.png", "characters/ana/sheet-v2-01.png", "locations/beach/location-v1-01.png"]:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_bytes(b"x")
    refs = asset_refs(plan, BOARD)
    assert refs["Ana"].name == "sheet-v2-01.png" and refs["Beach"].name == "location-v1-01.png"


def test_partly_visible_gets_no_ref_and_no_full_description():
    shot = SHOT.model_copy(update={"partly_visible": ["Ana"]})
    refs = {"Ana": Path("ana.png"), "Beach": Path("beach.png")}
    assert shot_refs(BOARD, shot, refs) == [Path("beach.png")]
    p = shot_prompt(BRIEF, BOARD, shot, refs)
    assert "Ana: only the part the action describes" in p and "grey bun" not in p and "Place (image 1):" in p
