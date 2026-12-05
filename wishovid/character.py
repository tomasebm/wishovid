"""Character: casting -> pick -> wardrobe -> sheet -> fix edits (DECISIONS #13).

  python -m wishovid.character cast  <plan.json> <name>
  python -m wishovid.character sheet <plan.json> <name> --pick 3 [--wardrobe "..."]
  python -m wishovid.character fix   <plan.json> <name> "remove the cap"
"""
import argparse
from pathlib import Path

from wishovid.images import generate
from wishovid.schema import Character, Storyboard

NO_TEXT = "No text, no lettering, no logos."


def casting_prompt(c: Character, look: str) -> str:
    # Plain clothes on purpose: the face is chosen first, the wardrobe after (as in the paid run).
    # No words about people or clothes: any mention of a t-shirt put a man behind the robot (DECISIONS #20).
    return (f"Casting photo of this character alone, facing the camera, plain grey background, soft even light. "
            f"{c.look} Photographic, {look}. {NO_TEXT}")


def sheet_prompt(c: Character, wardrobe: str) -> str:
    return ("Character sheet of the person or figure in image 1, three views side by side on a plain white "
            "background with even studio light: full body from the front, full body from the back, and a close "
            f"three-quarter portrait. Neutral standing pose. Same face and build as image 1. Wearing: {wardrobe} "
            f"{NO_TEXT}")


def fix_prompt(instruction: str) -> str:
    return f"Edit image 1. Change only this: {instruction} Keep everything else exactly the same. {NO_TEXT}"


def folder(plan_path: Path, name: str) -> Path:
    return plan_path.parent / "characters" / name.lower().replace(" ", "-")


def latest_sheet(folder: Path) -> Path | None:
    """The newest sheet version (sheet-v1, then each fix adds v2, v3...). This is the reference for the shots."""
    sheets = sorted(folder.glob("sheet-v*-01.png"), key=lambda p: int(p.stem.split("-v")[1].split("-")[0]))
    return sheets[-1] if sheets else None


def cast(c: Character, out: Path, look: str, n: int = 4) -> list[Path]:
    return generate(casting_prompt(c, look), out, "cast", "1:1", n=n)


def sheet(c: Character, out: Path, pick: int, wardrobe: str = "") -> Path:
    portrait = out / f"cast-{pick:02d}.png"
    return generate(sheet_prompt(c, wardrobe or c.clothing), out, "sheet-v1", "16:9", refs=[portrait])[0]


def fix(out: Path, instruction: str) -> Path:
    current = latest_sheet(out)
    version = int(current.stem.split("-v")[1].split("-")[0]) + 1
    return generate(fix_prompt(instruction), out, f"sheet-v{version}", "16:9", refs=[current])[0]


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("step", choices=["cast", "sheet", "fix"])
    args.add_argument("plan")
    args.add_argument("name")
    args.add_argument("instruction", nargs="?", default="")
    args.add_argument("--pick", type=int)
    args.add_argument("--wardrobe", default="")
    args.add_argument("--look", default="35mm film")
    args = args.parse_args()
    plan_path = Path(args.plan)
    board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
    c = next(c for c in board.characters if c.name == args.name)
    out = folder(plan_path, c.name)
    if args.step == "cast":
        print(cast(c, out, args.look))
    elif args.step == "sheet":
        print(sheet(c, out, args.pick, args.wardrobe))
    else:
        print(fix(out, args.instruction))
