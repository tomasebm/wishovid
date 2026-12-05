import pytest

from wishovid.images import request_body


def test_text_only():
    body = request_body("a kite", "9:16", 2, [], None)
    assert body == {"prompt": "a kite", "image_size": {"width": 768, "height": 1344}, "num_images": 2}


def test_refs_become_data_uris(tmp_path):
    ref = tmp_path / "face.png"
    ref.write_bytes(b"fake")
    body = request_body("a kite", "16:9", 1, [ref], 7)
    assert body["seed"] == 7
    assert body["image_urls"] == ["data:image/png;base64,ZmFrZQ=="]


def test_too_many_refs(tmp_path):
    refs = []
    for i in range(5):
        refs.append(tmp_path / f"{i}.png")
        refs[-1].write_bytes(b"x")
    with pytest.raises(ValueError, match="at most 4"):
        request_body("a kite", "16:9", 1, refs, None)
