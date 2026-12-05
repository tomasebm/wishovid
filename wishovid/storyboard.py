"""Storyboard output: a contact sheet PNG and one static HTML page (DECISIONS #24).

Try it:  python -m wishovid.storyboard briefs/lighthouse.md outputs/lighthouse-claude-opus-5-5
"""
import argparse
import html
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from wishovid import character, location
from wishovid.brief import Brief, load_brief
from wishovid.schema import Storyboard

TILE = 640  # contact sheet tile width in pixels


def latest_take(shots_dir: Path, number: int) -> Path | None:
    takes = sorted(shots_dir.glob(f"shot-{number:02d}-*.png"))
    return takes[-1] if takes else None


def contact_sheet(images: list[Path], out: Path, columns: int = 3) -> Path:
    tiles = [Image.open(p).convert("RGB") for p in images]
    tiles = [t.resize((TILE, round(t.height * TILE / t.width))) for t in tiles]
    height = tiles[0].height
    rows = -(-len(tiles) // columns)  # ceiling division
    sheet = Image.new("RGB", (columns * TILE, rows * height), "white")
    draw, font = ImageDraw.Draw(sheet), ImageFont.load_default(size=32)
    for i, tile in enumerate(tiles):
        x, y = (i % columns) * TILE, (i // columns) * height
        sheet.paste(tile, (x, y))
        draw.rectangle((x, y, x + 48, y + 44), fill="black")
        draw.text((x + 12, y + 4), str(i + 1), fill="white", font=font)
    sheet.save(out)
    return out


def page(brief: Brief, board: Storyboard, run_dir: Path, shot_images: dict[int, Path]) -> str:
    e = html.escape
    rel = lambda p: p.relative_to(run_dir).as_posix()
    cards = []
    for s in board.shots:
        img = f'<img src="{rel(shot_images[s.number])}">' if s.number in shot_images else "<p>(not rendered)</p>"
        cards.append(f"""<div class="card">{img}
<b>Shot {s.number}</b> · {e(s.framing)} · {s.lens_mm} mm · {e(s.height)} camera · {e(s.move)}<br>
{e(s.action)}<br><i>{e(s.mood)}</i> · {e(s.location)}</div>""")
    assets = []
    for c in board.characters:
        sheet = character.latest_sheet(character.folder(run_dir / "plan.json", c.name))
        if sheet:
            assets.append(f'<div class="card"><img src="{rel(sheet)}"><b>{e(c.name)}</b></div>')
    for loc in board.locations:
        pick = location.latest(location.folder(run_dir / "plan.json", loc.name))
        if pick:
            assets.append(f'<div class="card"><img src="{rel(pick)}"><b>{e(loc.name)}</b></div>')
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{e(board.title)}</title>
<style>body{{font-family:sans-serif;max-width:1400px;margin:auto;padding:16px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}} img{{width:100%}} .card{{font-size:14px}}</style>
</head><body>
<h1>{e(board.title)}</h1><p>{e(brief.idea)}</p>
<div class="grid">{"".join(cards)}</div>
<h2>Characters and locations</h2><div class="grid">{"".join(assets)}</div>
</body></html>"""


def make_storyboard(brief: Brief, board: Storyboard, run_dir: Path) -> tuple[Path, Path]:
    shots = {s.number: latest_take(run_dir / "shots", s.number) for s in board.shots}
    shots = {n: p for n, p in shots.items() if p}
    png = contact_sheet([shots[n] for n in sorted(shots)], run_dir / "storyboard.png")
    html_path = run_dir / "storyboard.html"
    html_path.write_text(page(brief, board, run_dir, shots), encoding="utf-8")
    return png, html_path


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("brief")
    args.add_argument("run_dir")
    args = args.parse_args()
    run_dir = Path(args.run_dir)
    board = Storyboard.model_validate_json((run_dir / "plan.json").read_text(encoding="utf-8"))
    print(make_storyboard(load_brief(args.brief), board, run_dir))
