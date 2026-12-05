"""Images with Flux2 Klein 9B on fal.ai (DECISIONS #3, #18).

Try it:  python -m wishovid.images "a red kite over a grey beach" outputs/test
"""
import base64
import json
import mimetypes
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

TEXT = "fal-ai/flux-2/klein/9b"        # prompt -> image
EDIT = "fal-ai/flux-2/klein/9b/edit"   # prompt + up to 4 reference images -> image
# About 1 megapixel each, so every image costs about the same (~$0.01).
SIZES = {"16:9": (1344, 768), "9:16": (768, 1344), "1:1": (1024, 1024)}


def data_uri(path: Path) -> str:
    # fal accepts images inline as data URIs, so there's no upload step.
    kind = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{kind};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"


def request_body(prompt: str, aspect: str, n: int, refs: list[Path], seed: int | None) -> dict:
    width, height = SIZES[aspect]
    body = {"prompt": prompt, "image_size": {"width": width, "height": height}, "num_images": n}
    if seed is not None:
        body["seed"] = seed
    if refs:
        if len(refs) > 4:
            raise ValueError("Flux2 Klein takes at most 4 reference images")
        body["image_urls"] = [data_uri(r) for r in refs]
    return body


def generate(prompt: str, out_dir: Path, name: str, aspect: str = "16:9", n: int = 1,
             refs: list[Path] = (), seed: int | None = None, first: int = 1) -> list[Path]:
    """Render n images and save them as out_dir/name-01.png ... (numbering starts at `first`),
    plus name.json with the settings."""
    load_dotenv()
    endpoint = EDIT if refs else TEXT
    response = requests.post(f"https://fal.run/{endpoint}", timeout=300,
                             headers={"Authorization": f"Key {os.environ['FAL_KEY']}"},
                             json=request_body(prompt, aspect, n, list(refs), seed))
    response.raise_for_status()
    result = response.json()

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, image in enumerate(result["images"], start=first):
        path = out_dir / f"{name}-{i:02d}.png"
        path.write_bytes(requests.get(image["url"], timeout=120).content)
        paths.append(path)
    # Keep what's needed to reproduce or compare the run (the reference images by path, not inline).
    settings = {"endpoint": endpoint, "prompt": prompt, "aspect": aspect, "refs": [str(r) for r in refs],
                "seed": result["seed"], "timings": result.get("timings"), "images": [str(p) for p in paths]}
    (out_dir / f"{name}-{first:02d}.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return paths


if __name__ == "__main__":
    print(generate(sys.argv[1], Path(sys.argv[2]), "test"))
