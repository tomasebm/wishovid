"""Storyboard -> one still per shot (Flux2 Klein 9B).

Try it:  python -m wishovid.shots briefs/lighthouse.md outputs/lighthouse/plan-claude-opus-5-5.json [--refs]
"""
import argparse
from pathlib import Path

from wishovid import character, location
from wishovid.brief import Brief, load_brief
from wishovid.images import generate
from wishovid.schema import Shot, Storyboard

HEIGHTS = {"ground": "camera on the ground", "low": "low camera looking up", "eye": "eye-level camera",
           "high": "high camera looking down", "overhead": "camera straight overhead"}


def shot_refs(board: Storyboard, shot: Shot, refs: dict[str, Path]) -> list[Path]:
    """Reference images for this shot: its characters first, then its location. Klein takes at most 4.
    A partly visible character gets no reference: its full-body sheet makes the model draw the whole body (DECISIONS #26)."""
    names = [*[c for c in shot.characters if c not in shot.partly_visible], shot.location]
    return [refs[n] for n in names if n in refs][:4]


def shot_prompt(brief: Brief, board: Storyboard, shot: Shot, refs: dict[str, Path]) -> str:
    used = shot_refs(board, shot, refs)
    lines = [f"A {shot.framing} shot on a {shot.lens_mm} mm lens, {HEIGHTS[shot.height]}.", shot.action]
    for c in board.characters:
        if c.name in shot.partly_visible:
            # Any full-body text or sheet makes the model draw the whole body; the action describes the part (DECISIONS #26).
            lines.append(f"{c.name}: only the part the action describes is in frame. Do not draw the rest of {c.name}.")
        elif c.name in shot.characters:
            ref = f" (image {used.index(refs[c.name]) + 1})" if c.name in refs and refs[c.name] in used else ""
            lines.append(f"{c.name}{ref}: {c.look} Wearing {c.clothing}")
    loc = next(l for l in board.locations if l.name == shot.location)
    ref = f" (image {used.index(refs[loc.name]) + 1})" if loc.name in refs and refs[loc.name] in used else ""
    lines.append(f"Place{ref}: {loc.description} Light: {loc.light}")
    lines.append(f"Look: {brief.look or 'cinematic still'}. Mood: {shot.mood}")
    if used:
        # A sheet shows each character three times; without this the model sometimes draws two (DECISIONS #22).
        lines.append("Each character appears exactly once in the scene.")
    lines.append("No text, no lettering, no logos, no captions.")
    return "\n".join(lines)


def asset_refs(plan_path: Path, board: Storyboard) -> dict[str, Path]:
    """Newest character sheet and location version for every name that has one."""
    found = {c.name: character.latest_sheet(character.folder(plan_path, c.name)) for c in board.characters}
    found |= {l.name: location.latest(location.folder(plan_path, l.name)) for l in board.locations}
    return {name: path for name, path in found.items() if path}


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
    args.add_argument("--refs", action="store_true", help="use the character sheets and location picks")
    args = args.parse_args()
    plan_path = Path(args.plan)
    board = Storyboard.model_validate_json(plan_path.read_text(encoding="utf-8"))
    refs = asset_refs(plan_path, board) if args.refs else {}
    out = plan_path.parent / f"shots-{plan_path.stem.removeprefix('plan-')}{'-refs' if refs else ''}"
    print(render_shots(load_brief(args.brief), board, out, refs))
