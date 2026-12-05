"""Versioned fix edits, shared by characters and locations.

Each asset is saved as <prefix>-v1-01.png; every fix edit adds v2, v3... The newest version is the
one the shots use as a reference.
"""
from pathlib import Path

from wishovid.images import generate


def version(path: Path) -> int:
    return int(path.stem.split("-v")[-1].split("-")[0])


def latest(folder: Path, prefix: str) -> Path | None:
    files = sorted(Path(folder).glob(f"{prefix}-v*-01.png"), key=version)
    return files[-1] if files else None


def fix_prompt(instruction: str) -> str:
    return (f"Edit image 1. Change only this: {instruction} Keep everything else exactly the same. "
            "No text, no lettering, no logos.")


def fix(folder: Path, prefix: str, instruction: str, aspect: str) -> Path:
    current = latest(folder, prefix)
    return generate(fix_prompt(instruction), folder, f"{prefix}-v{version(current) + 1}", aspect, refs=[current])[0]
