from pathlib import Path

from wishovid import location
from wishovid.brief import Brief
from wishovid.edits import latest
from wishovid.schema import Location

BEACH = Location(name="Storm Beach", description="Grey sand, kelp.", light="Overcast.")


def test_prompt_is_empty_and_textless():
    p = location.location_prompt(BEACH, "35mm film")
    assert "no people" in p and "Grey sand, kelp." in p and "no lettering" in p
    assert "inside the place" in p and "establishing" not in p  # "establishing" pulled the camera outside (DECISIONS #25)


def test_folder_name():
    assert location.folder(Path("outputs/x/plan.json"), "Storm Beach") == Path("outputs/x/locations/storm-beach")


def test_options_in_batches_of_four(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(location, "generate", lambda *a, n, first, **k: calls.append((n, first)) or [])
    location.options(Brief(title="T", idea="x"), BEACH, tmp_path, n=8)
    assert calls == [(4, 1), (4, 5)]


def test_pick_becomes_version_1(tmp_path):
    (tmp_path / "option-03.png").write_bytes(b"x")
    location.pick(tmp_path, 3)
    assert latest(tmp_path, "location").name == "location-v1-01.png"
