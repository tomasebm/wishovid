"""CLIP metrics for the benchmark (DECISIONS #7, #28).

  python -m wishovid.metrics benchmark/

For every benchmark/runs/<brief>/<side>/shot-NN.jpg:
- clip_score: how well the shot matches its action text (100 x cosine, 0 if negative).
- char_sim: cosine between the shot and the sheet of each character fully in it (<side>/refs/<name>.jpg), averaged.
Prints a table per brief and side, and saves results.csv with one row per shot.
"""
import csv
import sys
from pathlib import Path

from PIL import Image

from wishovid.schema import Storyboard

MODEL = "openai/clip-vit-large-patch14"


def shots_to_score(root: Path) -> list[dict]:
    """One dict per shot image found: brief, side, number, image path, action, characters with a sheet."""
    rows = []
    for plan_path in sorted(root.glob("runs/*/plan.json")):
        board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
        for side_dir in sorted(p for p in plan_path.parent.iterdir() if p.is_dir()):
            for shot in board.shots:
                image = side_dir / f"shot-{shot.number:02d}.jpg"
                if not image.exists():
                    continue
                full = [c for c in shot.characters if c not in shot.partly_visible]
                refs = [side_dir / "refs" / f"{c}.jpg" for c in full if (side_dir / "refs" / f"{c}.jpg").exists()]
                rows.append({"brief": plan_path.parent.name, "side": side_dir.name, "shot": shot.number,
                             "image": image, "action": shot.action, "refs": refs})
    return rows


def clip_score(cosine: float) -> float:
    return round(100 * max(cosine, 0.0), 2)


def summary(rows: list[dict]) -> list[dict]:
    """Mean clip_score and char_sim per brief and side."""
    groups = {}
    for r in rows:
        groups.setdefault((r["brief"], r["side"]), []).append(r)
    out = []
    for (brief, side), rs in groups.items():
        sims = [r["char_sim"] for r in rs if r["char_sim"] != ""]
        out.append({"brief": brief, "side": side, "shots": len(rs),
                    "clip_score": round(sum(r["clip_score"] for r in rs) / len(rs), 2),
                    "char_sim": round(sum(sims) / len(sims), 3) if sims else ""})
    return out


def score(rows: list[dict]) -> list[dict]:
    import torch  # heavy imports only when scoring
    from transformers import CLIPModel, CLIPProcessor
    model, proc = CLIPModel.from_pretrained(MODEL).eval(), CLIPProcessor.from_pretrained(MODEL)

    def unit(v):
        # transformers 5 returns an output object; its pooler_output is the projected embedding.
        v = getattr(v, "pooler_output", v)
        return torch.nn.functional.normalize(v, dim=-1)[0]

    def image_vec(path):
        with torch.no_grad():
            return unit(model.get_image_features(**proc(images=Image.open(path).convert("RGB"), return_tensors="pt")))

    def text_vec(text):
        # CLIP reads at most 77 tokens; longer actions are cut.
        with torch.no_grad():
            return unit(model.get_text_features(**proc(text=[text], return_tensors="pt", truncation=True, max_length=77)))

    sheets = {}
    for r in rows:
        shot = image_vec(r["image"])
        r["clip_score"] = clip_score(float(shot @ text_vec(r["action"])))
        sims = []
        for ref in r["refs"]:
            if ref not in sheets:
                sheets[ref] = image_vec(ref)
            sims.append(float(shot @ sheets[ref]))
        r["char_sim"] = round(sum(sims) / len(sims), 3) if sims else ""
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "benchmark")
    rows = score(shots_to_score(root))
    with open(root / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["brief", "side", "shot", "clip_score", "char_sim"])
        for r in rows:
            w.writerow([r["brief"], r["side"], r["shot"], r["clip_score"], r["char_sim"]])
    print(f"{'brief':<16}{'side':<6}{'shots':>6}{'clip_score':>12}{'char_sim':>10}")
    for s in summary(rows):
        print(f"{s['brief']:<16}{s['side']:<6}{s['shots']:>6}{s['clip_score']:>12}{s['char_sim']:>10}")
    print("saved", root / "results.csv")
