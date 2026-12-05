"""Location: batch of 8 options -> pick -> fix edits (DECISIONS #13).

  python -m wishovid.location options <brief.md> <plan.json> <name>
  python -m wishovid.location pick    <brief.md> <plan.json> <name> 3
  python -m wishovid.location fix     <brief.md> <plan.json> <name> "remove the sign"
"""
import argparse
import shutil
from pathlib import Path

from wishovid import edits
from wishovid.brief import Brief, load_brief
from wishovid.images import generate
from wishovid.schema import Location, Storyboard


def location_prompt(loc: Location, look: str) -> str:
    return (f"Empty location, no people, no animals. Wide view from inside the place, standing where a person would stand, "
            "eye-level camera, 28 mm lens. "
            f"{loc.description} Light: {loc.light} {look or 'Cinematic still'}. "
            "No text, no lettering on signs, no logos.")


def folder(plan_path: Path, name: str) -> Path:
    return plan_path.parent / "locations" / name.lower().replace(" ", "-")


def options(brief: Brief, loc: Location, out: Path, n: int = 8) -> list[Path]:
    paths = []
    for first in range(1, n + 1, 4):  # fal returns at most 4 images per call
        paths += generate(location_prompt(loc, brief.look), out, "option", brief.aspect,
                          n=min(4, n - first + 1), first=first)
    return paths


def pick(out: Path, number: int) -> Path:
    """The picked option becomes version 1, the reference for the shots."""
    return Path(shutil.copy(out / f"option-{number:02d}.png", out / "location-v1-01.png"))


def latest(out: Path) -> Path | None:
    return edits.latest(out, "location")


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("step", choices=["options", "pick", "fix"])
    args.add_argument("brief")
    args.add_argument("plan")
    args.add_argument("name")
    args.add_argument("value", nargs="?", default="", help="option number for pick, instruction for fix")
    args = args.parse_args()
    plan_path = Path(args.plan)
    brief = load_brief(args.brief)
    board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
    loc = next(l for l in board.locations if l.name == args.name)
    out = folder(plan_path, loc.name)
    if args.step == "options":
        print(options(brief, loc, out))
    elif args.step == "pick":
        print(pick(out, int(args.value)))
    else:
        print(edits.fix(out, "location", args.value, brief.aspect))
