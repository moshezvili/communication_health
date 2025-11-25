"""Test domain models."""

import pytest
from pydantic import ValidationError

from communication_health.domain.models import (
    CommunicationHealth,
    Conversation,
    DimensionScore,
    Turn,
)


def test_turn_model():
    """Test Turn model."""
    turn = Turn(speaker="Alice", text="Hello world")
    assert turn.speaker == "Alice"
    assert turn.text == "Hello world"
    assert turn.timestamp is None


def test_conversation_model():
    """Test Conversation model."""
    conv = Conversation(
        id="test-1",
        channel_type="meeting",
        turns=[
            Turn(speaker="Alice", text="Hello"),
            Turn(speaker="Bob", text="Hi"),
        ],
    )
    
    assert conv.id == "test-1"
    assert conv.channel_type == "meeting"
    assert len(conv.turns) == 2


def test_dimension_score_validation():
    """Test DimensionScore validation."""
    # Valid score
    score = DimensionScore(
        dimension_id="structural_balance",
        label="Structural Balance",
        score_1_to_5=4,
        explanation="Good balance",
    )
    assert score.score_1_to_5 == 4
    
    # Invalid score (out of range)
    with pytest.raises(ValidationError):
        DimensionScore(
            dimension_id="structural_balance",
            label="Structural Balance",
            score_1_to_5=6,  # Invalid
            explanation="Too high",
        )


def test_communication_health_model():
    """Test CommunicationHealth model."""
    health = CommunicationHealth(
        overall_score_1_to_5=4,
        summary="Good communication overall",
        dimensions=[
            DimensionScore(
                dimension_id="structural_balance",
                label="Structural Balance",
                score_1_to_5=4,
                explanation="Good balance",
            ),
        ],
    )
    
    assert health.overall_score_1_to_5 == 4
    assert len(health.dimensions) == 1
