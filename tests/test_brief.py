import pytest
from pydantic import ValidationError

from wishovid.brief import load_brief


def test_example_brief():
    b = load_brief("briefs/lighthouse.md")
    assert b.title == "The lighthouse robot"
    assert b.aspect == "16:9"
    assert b.shots == 6
    assert b.idea.startswith("A lighthouse keeper")


def test_defaults(tmp_path):
    f = tmp_path / "b.md"
    f.write_text("# Hi\n\nA cat on a roof.\n")
    b = load_brief(f)
    assert (b.aspect, b.shots, b.idea) == ("16:9", 6, "A cat on a roof.")


def test_bad_aspect(tmp_path):
    f = tmp_path / "b.md"
    f.write_text("# Hi\naspect: 4:3\nA cat.\n")
    with pytest.raises(ValidationError):
        load_brief(f)
