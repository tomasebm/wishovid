"""Read a brief: one markdown file per idea (format in README)."""
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class Brief(BaseModel):
    title: str
    aspect: Literal["16:9", "9:16", "1:1"] = "16:9"
    shots: int = Field(6, ge=1, le=12)
    look: str = ""
    idea: str


def load_brief(path: str | Path) -> Brief:
    title, fields, idea = "", {}, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition(":")
        if line.startswith("# "):
            title = line[2:].strip()
        elif key.strip() in ("aspect", "shots", "look"):
            fields[key.strip()] = value.strip()
        elif line.strip():
            idea.append(line.strip())
    return Brief(title=title, idea=" ".join(idea), **fields)
