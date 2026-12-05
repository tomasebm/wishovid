"""The storyboard the planner LLM must return. Its JSON schema (descriptions included) is sent as the output format."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Strict(BaseModel):
    # extra="forbid" puts additionalProperties: false in the schema, which strict structured output requires
    model_config = ConfigDict(extra="forbid")


class Character(Strict):
    name: str
    look: str = Field(description="Body only: face, age, build, hair, skin. No clothing.")
    clothing: str = Field(description="Everything worn or carried. Same in every shot.")


class Location(Strict):
    name: str
    description: str = Field(description="The empty place, no people in it.")
    light: str


class Shot(Strict):
    number: int
    location: str = Field(description="Name of one declared location.")
    # Camera as separate parts instead of free text, so framing, lens and move can't contradict
    # each other (DECISIONS #19, after github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5).
    framing: Literal["wide", "medium", "close-up", "extreme close-up"]
    lens_mm: int = Field(ge=14, le=200, description="Full-frame focal length in mm.")
    height: Literal["ground", "low", "eye", "high", "overhead"]
    move: Literal["static", "push in", "pull out", "pan", "tilt", "track", "orbit", "crane", "handheld"] = Field(
        description="Exactly one move. Static unless the move has a reason.")
    action: str = Field(description="Who does what, and which part of a character shows if only part is in frame. Appearance is not an action.")
    characters: list[str] = Field(description="Names of declared characters visible in the shot.")
    partly_visible: list[str] = Field(description="Characters of whom only part is in frame (buried, hidden, cut off). "
                                                  "Usually empty.")
    mood: str

    @model_validator(mode="before")
    @classmethod
    def older_plans(cls, data):
        # Plans saved before partly_visible existed (DECISIONS #26).
        if isinstance(data, dict):
            data.setdefault("partly_visible", [])
        return data


class Storyboard(Strict):
    title: str
    characters: list[Character]
    locations: list[Location]
    shots: list[Shot]

    @model_validator(mode="after")
    def check_shots(self):
        names = {c.name for c in self.characters}
        places = {loc.name for loc in self.locations}
        for i, shot in enumerate(self.shots, start=1):
            if shot.number != i:
                raise ValueError(f"shot {shot.number} should be numbered {i}")
            unknown = set(shot.characters) - names
            if set(shot.partly_visible) - set(shot.characters):
                raise ValueError(f"shot {i}: partly_visible must also be in characters")
            if unknown:
                raise ValueError(f"shot {i} uses unknown characters: {sorted(unknown)}")
            if shot.location not in places:
                raise ValueError(f"shot {i} uses unknown location: {shot.location}")
        return self
