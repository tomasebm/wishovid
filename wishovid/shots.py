"""Storyboard -> one still per shot (Flux2 Klein 9B).

Try it:  python -m wishovid.shots briefs/lighthouse.md outputs/lighthouse/plan-claude-opus-5-5.json
"""
import argparse
from pathlib import Path

from wishovid.brief import Brief, load_brief
from wishovid.images import generate
from wishovid.schema import Shot, Storyboard

HEIGHTS = {"ground": "camera on the ground", "low": "low camera looking up", "eye": "eye-level camera",
           "high": "high camera looking down", "overhead": "camera straight overhead"}


def shot_refs(board: Storyboard, shot: Shot, refs: dict[str, Path]) -> list[Path]:
    """Reference images for this shot: its characters first, then its location. Klein takes at most 4."""
    names = [*shot.characters, shot.location]
    return [refs[n] for n in names if n in refs][:4]


def shot_prompt(brief: Brief, board: Storyboard, shot: Shot, refs: dict[str, Path]) -> str:
    used = shot_refs(board, shot, refs)
    lines = [f"A {shot.framing} shot on a {shot.lens_mm} mm lens, {HEIGHTS[shot.height]}.", shot.action]
    for c in board.characters:
        if c.name in shot.characters:
            ref = f" (image {used.index(refs[c.name]) + 1})" if c.name in refs and refs[c.name] in used else ""
            lines.append(f"{c.name}{ref}: {c.look} Wearing {c.clothing}")
    loc = next(l for l in board.locations if l.name == shot.location)
    ref = f" (image {used.index(refs[loc.name]) + 1})" if loc.name in refs and refs[loc.name] in used else ""
    lines.append(f"Place{ref}: {loc.description} Light: {loc.light}")
    lines.append(f"Look: {brief.look or 'cinematic still'}. Mood: {shot.mood}")
    lines.append("No text, no lettering, no logos, no captions.")
    return "\n".join(lines)


def render_shots(brief: Brief, board: Storyboard, out_dir: Path, refs: dict[str, Path] = {}) -> list[Path]:
    """refs maps a character or location name to its reference image (from the casting and location steps)."""
    paths = []
    for shot in board.shots:
        prompt = shot_prompt(brief, board, shot, refs)
        paths += generate(prompt, out_dir, f"shot-{shot.number:02d}", brief.aspect,
                          refs=shot_refs(board, shot, refs))
        print("shot", shot.number, "done")
    return paths


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("brief")
    args.add_argument("plan")
    args = args.parse_args()
    plan_path = Path(args.plan)
    board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
    out = plan_path.parent / f"shots-{plan_path.stem.removeprefix('plan-')}"
    print(render_shots(load_brief(args.brief), board, out))
