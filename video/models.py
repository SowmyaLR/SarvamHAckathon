from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Expression = Literal[
    "neutral",
    "happy",
    "thinking",
    "surprised",
    "serious",
]

Action = Literal[
    "present",
    "explain",
    "react",
    "point",
    "celebrate",
]

Background = Literal[
    "studio",
    "office",
    "classroom",
    "abstract",
]

Character = Literal[
    "presenter",
    "developer",
    "robot",
]

Motion = Literal[
    "zoom_in",
    "zoom_out",
    "pan_left",
    "pan_right",
    "static",
]


class VideoScene(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    title: str = Field(
        min_length=1,
        max_length=60,
    )

    narration: str = Field(
        min_length=10,
        max_length=300,
    )

    character: Character
    expression: Expression
    action: Action
    background: Background
    motion: Motion

    prop: str = Field(
        min_length=1,
        max_length=30,
    )

    source_asset: str = Field(
        max_length=20
    )

    references: list[int] = Field(
        min_length=1,
        max_length=5,
    )


class Storyboard(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    title: str = Field(
        min_length=1,
        max_length=100,
    )

    scenes: list[VideoScene] = Field(
        min_length=5,
        max_length=7,
    )