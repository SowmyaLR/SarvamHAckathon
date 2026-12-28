from typing import Annotated, Literal

from pydantic import BaseModel, Field

from story import Card, Story


SourceType = Literal[
    "product",
    "open_source_project",
    "technical_article",
    "research",
    "personal_experience",
    "news",
    "educational",
    "other",
]


ContentIntent = Literal[
    "Auto-detect",
    "Product launch",
    "Build in public",
    "Personal journey",
    "Knowledge sharing",
    "Thought leadership",
    "Product review",
    "Awareness",
]


Perspective = Literal[
    "Auto / Neutral",
    "Creator / Founder",
    "Reader / Learner",
    "Independent reviewer",
    "Educator",
    "Personal experience",
]


Emotion = Literal[
    "neutral",
    "curiosity",
    "frustration",
    "surprise",
    "excitement",
    "reflection",
    "hope",
    "joy",
    "concern",
    "determination",
]


class CreatorContext(BaseModel):
    source_type: Literal["URL", "Text", "Voice"]

    thoughts: str = Field(
        default="",
        max_length=3000,
    )

    intent: ContentIntent = "Auto-detect"

    perspective: Perspective = "Auto / Neutral"


References = Annotated[list[int], Field(min_length=1)]
Differentiator = Annotated[str, Field(min_length=1, max_length=100)]
ProtectedTerm = Annotated[str, Field(min_length=1, max_length=100)]


class SourceIdentity(BaseModel, extra="forbid"):
    source_type: SourceType
    primary_entity: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=60)
    problem: str = Field(max_length=160)
    significance: str = Field(max_length=160)
    differentiators: list[Differentiator] = Field(max_length=3)
    protected_terms: list[ProtectedTerm] = Field(max_length=5)


class EditorialStrategy(BaseModel, extra="forbid"):
    intent: str = Field(min_length=1, max_length=60)
    perspective: str = Field(min_length=1, max_length=60)
    framework: str = Field(min_length=1, max_length=60)
    angle: str = Field(min_length=1, max_length=140)
    hook: str = Field(min_length=1, max_length=140)
    takeaway: str = Field(min_length=1, max_length=140)


class NarrativeBeat(BaseModel, extra="forbid"):
    purpose: str = Field(min_length=1, max_length=60)
    description: str = Field(min_length=1, max_length=140)
    emotion: Emotion
    references: References


class EditorialCard(Card):
    references: References


class EditorialStory(Story):
    caption: str = Field(min_length=1, max_length=1200)
    references: References
    cards: list[EditorialCard] = Field(min_length=3, max_length=3)


class EditorialDraft(BaseModel, extra="forbid"):
    identity: SourceIdentity
    strategy: EditorialStrategy
    narrative: list[NarrativeBeat] = Field(min_length=3, max_length=3)
    content: EditorialStory
