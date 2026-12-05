from pathlib import Path

from wishovid.character import casting_prompt, folder, latest_sheet, sheet_prompt
from wishovid.edits import fix_prompt
from wishovid.schema import Character

ANA = Character(name="Ana Lu", look="60s, grey bun.", clothing="yellow raincoat.")


def test_casting_leaves_out_the_wardrobe():
    p = casting_prompt(ANA, "35mm film")
    assert "60s, grey bun." in p and "raincoat" not in p


def test_sheet_uses_wardrobe_and_image_1():
    p = sheet_prompt(ANA, "a red scarf.")
    assert "image 1" in p and "a red scarf." in p and "front" in p and "back" in p


def test_fix_keeps_everything_else():
    assert "Keep everything else exactly the same" in fix_prompt("remove the cap.")


def test_folder_name():
    assert folder(Path("outputs/x/plan.json"), "Ana Lu") == Path("outputs/x/characters/ana-lu")


def test_latest_sheet_is_highest_version(tmp_path):
    assert latest_sheet(tmp_path) is None
    for v in (1, 2, 10):
        (tmp_path / f"sheet-v{v}-01.png").write_bytes(b"x")
    assert latest_sheet(tmp_path).name == "sheet-v10-01.png"
