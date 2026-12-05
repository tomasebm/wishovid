"""Blind side-by-side rating page (DECISIONS #7, #29).

  python -m wishovid.rating benchmark/

Writes benchmark/rate.html: one page, no server, works offline. It shows each shot that has both a free
and a paid image, in random left/right order, with the shot's action. The rater picks left, right or tie.
"Download ratings" saves ratings.json; move it to benchmark/ratings.json.
"""
import json
import random
import sys
from pathlib import Path

from wishovid.schema import Storyboard

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Wishovid blind rating</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#111;color:#eee}
header{padding:12px 20px;display:flex;gap:20px;align-items:center}
#pair{display:flex;gap:12px;padding:0 20px}
#pair figure{flex:1;margin:0;cursor:pointer;border:3px solid transparent}
#pair figure:hover{border-color:#e9a23b}
#pair img{width:100%;display:block}
#action{padding:12px 20px;max-width:1100px;line-height:1.4}
button{font-size:16px;padding:8px 16px}
</style></head><body>
<header><b>Which still fits the shot better?</b><span id="count"></span>
<button onclick="pick('tie')">Tie</button><button onclick="back()">Back</button>
<button onclick="download()">Download ratings</button></header>
<p id="action"></p>
<div id="pair"><figure onclick="pick('left')"><img id="left"><figcaption>A</figcaption></figure>
<figure onclick="pick('right')"><img id="right"><figcaption>B</figcaption></figure></div>
<script>
const PAIRS = __PAIRS__;
const KEY = "wishovid-ratings";
let ratings = JSON.parse(localStorage.getItem(KEY) || "{}");
let i = 0;
function show() {
  while (i < PAIRS.length && ratings[PAIRS[i].id]) i++;
  document.getElementById("count").textContent = Object.keys(ratings).length + " / " + PAIRS.length + " rated";
  if (i >= PAIRS.length) { document.getElementById("action").textContent = "All done. Download the ratings."; return; }
  const p = PAIRS[i];
  document.getElementById("action").textContent = p.brief + ", shot " + p.shot + ": " + p.action;
  document.getElementById("left").src = p.left;
  document.getElementById("right").src = p.right;
}
function pick(choice) {
  if (i >= PAIRS.length) return;
  const p = PAIRS[i];
  // Store the winning side's name, not left/right, so the result doesn't depend on the order shown.
  ratings[p.id] = choice === "tie" ? "tie" : (choice === "left" ? p.left_side : p.right_side);
  localStorage.setItem(KEY, JSON.stringify(ratings));
  i++; show();
}
function back() {
  i = Math.max(0, i - 1);
  delete ratings[PAIRS[i].id];
  localStorage.setItem(KEY, JSON.stringify(ratings));
  show();
}
function download() {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(ratings, null, 2)], {type: "application/json"}));
  a.download = "ratings.json";
  a.click();
}
show();
</script></body></html>
"""


def pairs(root: Path, rng: random.Random) -> list[dict]:
    """Every shot with both free/ and paid/ images, sides in random order, pairs shuffled."""
    out = []
    for plan_path in sorted(root.glob("runs/*/plan.json")):
        board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
        run = plan_path.parent
        for shot in board.shots:
            name = f"shot-{shot.number:02d}.jpg"
            if not ((run / "free" / name).exists() and (run / "paid" / name).exists()):
                continue
            left, right = rng.sample(["free", "paid"], 2)
            out.append({"id": f"{run.name}/{shot.number}", "brief": run.name, "shot": shot.number,
                        "action": shot.action, "left_side": left, "right_side": right,
                        "left": f"runs/{run.name}/{left}/{name}", "right": f"runs/{run.name}/{right}/{name}"})
    rng.shuffle(out)
    return out


def page(pair_list: list[dict]) -> str:
    # "</" is escaped so text inside the data can't close the script tag.
    return PAGE.replace("__PAIRS__", json.dumps(pair_list).replace("</", "<\\/"))


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "benchmark")
    found = pairs(root, random.Random())
    (root / "rate.html").write_text(page(found), encoding="utf-8")
    print(f"{len(found)} pairs -> {root / 'rate.html'}")
