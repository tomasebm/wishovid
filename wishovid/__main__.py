"""Run the whole pipeline, stopping at each choice (DECISIONS #23).

  python -m wishovid run briefs/lighthouse.md [--model claude-opus-5-5]
  python -m wishovid run briefs/lighthouse.md --pick 3      # answer the current choice
  python -m wishovid run briefs/lighthouse.md --redo 2      # new take of shot 2

Everything is saved in outputs/<brief>-<model>/. What's already there is skipped, so running
the same command again just continues.
"""
import argparse
import sys
from pathlib import Path

from wishovid import character, location
from wishovid.brief import load_brief
from wishovid.images import generate
from wishovid.planner import DEFAULT_MODEL, plan
from wishovid.schema import Storyboard
from wishovid.shots import asset_refs, shot_prompt, shot_refs
from wishovid.storyboard import make_storyboard


def stop(message: str, command: str):
    print(f"\n{message}\nThen run:  {command}")
    sys.exit(0)


def takes(folder: Path, number: int) -> list[Path]:
    return sorted(folder.glob(f"shot-{number:02d}-*.png"))


def run(brief_path: str, model: str, pick: int | None, wardrobe: str, redo: int | None, out: str | None = None):
    brief = load_brief(brief_path)
    run_dir = Path(out) if out else Path("outputs") / f"{Path(brief_path).stem}-{model.replace('/', '_')}"
    again = f"python -m wishovid run {brief_path} --model {model}" + (f" --out {out}" if out else "")

    # 1. Plan
    plan_path = run_dir / "plan.json"
    if not plan_path.exists():
        run_dir.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(plan(brief, model).model_dump_json(indent=2), encoding="utf-8")
        print("plan saved:", plan_path)
    board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))

    # 2. Characters: casting -> pick -> sheet
    for c in board.characters:
        out = character.folder(plan_path, c.name)
        if character.latest_sheet(out):
            continue
        if not list(out.glob("cast-*.png")):
            character.cast(c, out, brief.look)
        if pick is None:
            stop(f"Pick a casting option for {c.name}: {out}\\cast-01..04.png", f"{again} --pick N")
        character.sheet(c, out, pick, wardrobe)
        print(f"{c.name}: sheet from option {pick}")
        pick = None  # a pick answers one choice only

    # 3. Locations: 8 options -> pick
    for loc in board.locations:
        out = location.folder(plan_path, loc.name)
        if location.latest(out):
            continue
        if not list(out.glob("option-*.png")):
            location.options(brief, loc, out)
        if pick is None:
            stop(f"Pick a location option for {loc.name}: {out}\\option-01..08.png", f"{again} --pick N")
        location.pick(out, pick)
        print(f"{loc.name}: option {pick}")
        pick = None

    # 4. Shots, with the sheets and locations as references. A redo adds a new take.
    refs = asset_refs(plan_path, board)
    shots_dir = run_dir / "shots"
    for shot in board.shots:
        existing = takes(shots_dir, shot.number)
        if existing and shot.number != redo:
            continue
        generate(shot_prompt(brief, board, shot, refs), shots_dir, f"shot-{shot.number:02d}", brief.aspect,
                 refs=shot_refs(board, shot, refs), first=len(existing) + 1)
        print(f"shot {shot.number}: take {len(existing) + 1}")
    png, page = make_storyboard(brief, board, run_dir)  # uses the newest take of each shot
    print(f"\nDone: {page} and {png}. To redo a shot:  {again} --redo N")


if __name__ == "__main__":
    args = argparse.ArgumentParser(prog="python -m wishovid")
    args.add_argument("command", choices=["run"])
    args.add_argument("brief")
    args.add_argument("--model", default=DEFAULT_MODEL)
    args.add_argument("--pick", type=int)
    args.add_argument("--wardrobe", default="", help="only with a casting pick; default is the plan's clothing")
    args.add_argument("--redo", type=int)
    args.add_argument("--out", help="run folder (default outputs/<brief>-<model>)")
    args = args.parse_args()
    run(args.brief, args.model, args.pick, args.wardrobe, args.redo, args.out)
