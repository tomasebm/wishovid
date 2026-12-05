import pytest
from pydantic import ValidationError

from wishovid.schema import Storyboard


def board(**changes):
    data = {
        "title": "Test",
        "characters": [{"name": "Ana", "look": "60s, grey bun", "clothing": "yellow raincoat"}],
        "locations": [{"name": "Beach", "description": "empty beach", "light": "overcast"}],
        "shots": [
            {"number": 1, "location": "Beach", "framing": "wide", "lens_mm": 35, "height": "eye", "move": "static", "action": "Ana walks",
             "characters": ["Ana"], "mood": "calm"},
        ],
    }
    data.update(changes)
    return data


def test_valid():
    assert Storyboard.model_validate(board()).shots[0].framing == "wide"


def test_unknown_character():
    shot = board()["shots"][0] | {"characters": ["Bob"]}
    with pytest.raises(ValidationError, match="unknown characters"):
        Storyboard.model_validate(board(shots=[shot]))


def test_bad_numbering():
    shot = board()["shots"][0] | {"number": 2}
    with pytest.raises(ValidationError, match="numbered 1"):
        Storyboard.model_validate(board(shots=[shot]))


def test_unknown_location():
    shot = board()["shots"][0] | {"location": "Moon"}
    with pytest.raises(ValidationError, match="unknown location"):
        Storyboard.model_validate(board(shots=[shot]))


def test_bad_framing():
    shot = board()["shots"][0] | {"framing": "drone"}
    with pytest.raises(ValidationError):
        Storyboard.model_validate(board(shots=[shot]))


def test_bad_lens():
    shot = board()["shots"][0] | {"lens_mm": 5}
    with pytest.raises(ValidationError):
        Storyboard.model_validate(board(shots=[shot]))


def test_schema_exports():
    assert "shots" in Storyboard.model_json_schema()["properties"]


def test_older_plans_without_partly_visible_load():
    assert Storyboard.model_validate(board()).shots[0].partly_visible == []


def test_partly_visible_must_be_in_shot():
    import pytest
    b = board()
    b["shots"][0]["partly_visible"] = ["Nobody"]
    with pytest.raises(ValueError):
        Storyboard.model_validate(b)


def test_partly_visible_is_required_in_schema():
    assert "partly_visible" in Storyboard.model_json_schema()["$defs"]["Shot"]["required"]
