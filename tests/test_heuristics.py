"""Test heuristics computation."""

from communication_health.domain.heuristics import (
    compute_gini_coefficient,
    compute_heuristics,
    has_conflict_markers,
    has_next_step_markers,
)
from communication_health.domain.models import Conversation, Turn


def test_gini_coefficient():
    """Test Gini coefficient calculation."""
    # Perfect equality
    assert compute_gini_coefficient([1, 1, 1, 1]) < 0.01
    
    # High inequality (0s included makes it less than 1.0)
    assert compute_gini_coefficient([0, 0, 0, 100]) > 0.7
    
    # Moderate inequality
    gini = compute_gini_coefficient([10, 20, 30, 40])
    assert 0.1 < gini < 0.4


def test_next_step_markers():
    """Test next-step marker detection."""
    assert has_next_step_markers("Let's discuss next steps")
    assert has_next_step_markers("Action items: send email by Monday")
    assert has_next_step_markers("The deadline is Friday")
    assert not has_next_step_markers("We had a good discussion")


def test_conflict_markers():
    """Test conflict marker detection."""
    assert has_conflict_markers("I disagree with this approach")
    assert has_conflict_markers("I'm concerned about the timeline")
    assert has_conflict_markers("I don't think this will work")
    assert not has_conflict_markers("I agree, sounds good")


def test_compute_heuristics():
    """Test heuristic computation on a conversation."""
    conversation = Conversation(
        id="test-1",
        channel_type="meeting",
        turns=[
            Turn(speaker="Alice", text="Hello everyone, let's start the meeting."),
            Turn(speaker="Bob", text="Thanks Alice. I have a concern about the timeline."),
            Turn(speaker="Alice", text="What's your concern?"),
            Turn(speaker="Bob", text="We might not meet the deadline by Friday."),
            Turn(speaker="Charlie", text="I agree with Bob. Let's discuss next steps."),
        ],
    )
    
    heuristics = compute_heuristics(conversation)
    
    assert heuristics.total_turns == 5
    assert len(heuristics.speakers) == 3
    assert heuristics.num_questions == 1
    assert heuristics.has_explicit_next_steps is True
    assert heuristics.has_conflict_markers is True
    
    # Check that Gini is reasonable
    assert 0 <= heuristics.gini_participation <= 1
