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
    framing: Literal["wide", "medium", "close-up", "extreme close-up"]
    camera: str = Field(description="Angle, height, lens, movement.")
    action: str = Field(description="Who does what. Appearance is not an action.")
    characters: list[str] = Field(description="Names of declared characters visible in the shot.")
    mood: str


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
            if unknown:
                raise ValueError(f"shot {i} uses unknown characters: {sorted(unknown)}")
            if shot.location not in places:
                raise ValueError(f"shot {i} uses unknown location: {shot.location}")
        return self
