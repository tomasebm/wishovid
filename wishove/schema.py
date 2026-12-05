"""The storyboard the planner LLM must return. Its JSON schema is sent as the output format."""
from typing import Literal

from pydantic import BaseModel, model_validator


class Character(BaseModel):
    name: str
    look: str      # face, age, build, hair: what stays the same in every shot
    clothing: str


class Location(BaseModel):
    name: str
    description: str  # the empty place, no people
    light: str


class Shot(BaseModel):
    number: int
    framing: Literal["wide", "medium", "close-up", "extreme close-up"]
    camera: str   # angle, height, lens
    action: str   # what happens, who does it
    characters: list[str]  # names from Storyboard.characters
    mood: str


class Storyboard(BaseModel):
    title: str
    characters: list[Character]
    location: Location
    shots: list[Shot]

    @model_validator(mode="after")
    def check_shots(self):
        names = {c.name for c in self.characters}
        for i, shot in enumerate(self.shots, start=1):
            if shot.number != i:
                raise ValueError(f"shot {shot.number} should be numbered {i}")
            unknown = set(shot.characters) - names
            if unknown:
                raise ValueError(f"shot {i} uses unknown characters: {sorted(unknown)}")
        return self
