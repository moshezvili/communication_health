"""Domain models for communication health analysis."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class Turn(BaseModel):
    """A single turn in a conversation."""

    speaker: str
    text: str
    timestamp: datetime | None = None


class Conversation(BaseModel):
    """A conversation to be analyzed."""

    id: str
    channel_type: Literal["email", "chat", "meeting"]
    turns: list[Turn]
    metadata: dict[str, Any] = Field(default_factory=dict)


class SpeakerStats(BaseModel):
    """Statistics for a single speaker in a conversation."""

    speaker: str
    turns: int
    word_count: int
    share_of_words: float


class HeuristicFeatures(BaseModel):
    """Hard metrics computed from conversation transcript (no LLM)."""

    total_turns: int
    total_words: int
    speakers: list[SpeakerStats]
    gini_participation: float
    max_speaker_share: float
    num_questions: int
    question_ratio: float
    has_explicit_next_steps: bool
    has_conflict_markers: bool


DimensionId = Literal[
    "structural_balance",
    "semantic_coherence",
    "affective_safety",
    "responsivity",
    "clarity_actionability",
    "risk_conflict",
]


class DimensionScore(BaseModel):
    """Score for a single communication health dimension."""

    dimension_id: DimensionId
    label: str
    score_1_to_5: int = Field(ge=1, le=5)
    explanation: str
    flags: list[str] = Field(default_factory=list)


class CommunicationHealth(BaseModel):
    """Overall communication health assessment."""

    overall_score_1_to_5: int = Field(ge=1, le=5)
    summary: str
    dimensions: list[DimensionScore]
    global_flags: list[str] = Field(default_factory=list)
