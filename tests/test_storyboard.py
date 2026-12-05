from PIL import Image

from tests.test_schema import board
from wishovid.brief import Brief
from wishovid.schema import Storyboard
from wishovid.storyboard import latest_take, make_storyboard

BOARD = Storyboard.model_validate(board(title="Kite <day>"))


def test_latest_take(tmp_path):
    for name in ["shot-01-01.png", "shot-01-02.png", "shot-02-01.png"]:
        (tmp_path / name).write_bytes(b"x")
    assert latest_take(tmp_path, 1).name == "shot-01-02.png"
    assert latest_take(tmp_path, 3) is None


def test_makes_png_and_escaped_html(tmp_path):
    (tmp_path / "shots").mkdir()
    Image.new("RGB", (1344, 768), "grey").save(tmp_path / "shots" / "shot-01-01.png")
    png, page = make_storyboard(Brief(title="T", idea="A <kite>."), BOARD, tmp_path)
    assert Image.open(png).size == (3 * 640, 366)
    text = page.read_text(encoding="utf-8")
    assert 'src="shots/shot-01-01.png"' in text
    assert "Kite &lt;day&gt;" in text and "A &lt;kite&gt;." in text
