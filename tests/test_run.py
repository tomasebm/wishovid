"""The run command with every paid call replaced by a fake that just writes files."""
from contextlib import nullcontext
from pathlib import Path

import pytest

import wishovid.__main__ as main
from tests.test_schema import board
from wishovid.schema import Storyboard


def touch(*paths):
    for p in paths:
        Path(p).parent.mkdir(parents=True, exist_ok=True)
        Path(p).write_bytes(b"x")
    return [Path(p) for p in paths]


@pytest.fixture
def fake(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    touch("briefs/b.md")
    Path("briefs/b.md").write_text("# B\nshots: 1\nA walk.\n")
    monkeypatch.setattr(main, "plan", lambda brief, model: Storyboard.model_validate(board()))
    monkeypatch.setattr(main.character, "cast", lambda c, out, look: touch(*(out / f"cast-0{i}.png" for i in range(1, 5))))
    monkeypatch.setattr(main.character, "sheet", lambda c, out, pick, wardrobe: touch(out / "sheet-v1-01.png"))
    monkeypatch.setattr(main.location, "options", lambda brief, loc, out: touch(*(out / f"option-0{i}.png" for i in range(1, 9))))
    monkeypatch.setattr(main, "generate", lambda prompt, folder, name, aspect, refs, first: touch(folder / f"{name}-{first:02d}.png"))
    monkeypatch.setattr(main, "make_storyboard", lambda brief, board, run_dir: touch(run_dir / "storyboard.png", run_dir / "storyboard.html"))
    return Path("outputs/b-m")


def run(**kw):
    with pytest.raises(SystemExit) if kw.pop("stops", False) else nullcontext():
        main.run("briefs/b.md", "m", kw.get("pick"), "", kw.get("redo"))


def test_stops_at_each_pick_then_finishes(fake):
    run(stops=True)                      # plan + casting, then waits
    assert (fake / "plan.json").exists() and not list(fake.glob("characters/ana/sheet-*"))
    run(stops=True, pick=2)              # sheet for Ana, then location options, waits
    assert list(fake.glob("characters/ana/sheet-v1-01.png"))
    run(pick=5)                          # location pick, then the shot
    assert (fake / "locations/beach/location-v1-01.png").exists()
    assert (fake / "shots/shot-01-01.png").exists()


def test_redo_adds_a_take(fake):
    run(stops=True); run(stops=True, pick=1); run(pick=1)
    run(redo=1)
    assert (fake / "shots/shot-01-02.png").exists()
