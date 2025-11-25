"""Integration tests for agents with real LLM calls.

These tests require a valid OPENAI_API_KEY in the .env file.
They test that:
1. Agents can call the LLM
2. Structured outputs are returned correctly
3. The full workflow executes end-to-end
"""

import pytest

from communication_health.agents.affective_agent import score_affective_safety
from communication_health.agents.aggregator_agent import aggregate_scores
from communication_health.agents.context_router_agent import classify_context
from communication_health.agents.semantic_agent import score_semantic_coherence
from communication_health.agents.structural_agent import score_structural_balance
from communication_health.config import settings
from communication_health.domain.heuristics import compute_heuristics
from communication_health.domain.models import Conversation, DimensionScore, Turn
from communication_health.domain.normalization import normalize_conversation
from communication_health.workflows.communication_graph import (
    analyze_conversation,
)
from communication_health.workflows.state import GraphState

# Skip all tests in this file if no API key is set
pytestmark = pytest.mark.skipif(
    not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "your_openai_api_key_here",
    reason="OPENAI_API_KEY not set in environment"
)


@pytest.fixture
def sample_conversation():
    """Create a sample conversation for testing."""
    return Conversation(
        id="test-meeting-001",
        channel_type="meeting",
        turns=[
            Turn(speaker="Alice", text="Good morning everyone, let's start our planning session."),
            Turn(speaker="Bob", text="Thanks Alice. I'm concerned about the project timeline."),
            Turn(speaker="Alice", text="What specifically concerns you?"),
            Turn(speaker="Bob", text="We have too many features and not enough time for proper testing."),
            Turn(speaker="Charlie", text="I agree with Bob. Quality should be our priority."),
            Turn(speaker="Alice", text="Those are valid points. Let's discuss next steps."),
            Turn(speaker="Bob", text="Can we extend the deadline by two weeks?"),
            Turn(speaker="Alice", text="I'll check with the product team. Charlie, can you estimate testing time?"),
            Turn(speaker="Charlie", text="Sure, I'll have that ready by Friday."),
            Turn(speaker="Alice", text="Great, thanks everyone for the constructive discussion."),
        ],
    )


@pytest.fixture
def prepared_state(sample_conversation):
    """Create a state with normalized text and heuristics."""
    state = GraphState(conversation=sample_conversation)
    state.normalized_text = normalize_conversation(sample_conversation)
    state.heuristics = compute_heuristics(sample_conversation)
    return state


def test_context_classification(prepared_state):
    """Test that context classification returns a valid context."""
    result = classify_context(prepared_state)
    
    # classify_context returns the updated GraphState
    assert isinstance(result, GraphState)
    assert isinstance(result.context, str)
    assert result.context in [
        "internal_team",
        "sales_call",
        "support",
        "executive",
        "customer_feedback",
        "performance_review",
        "unknown",
    ]
    
    print(f"\n✅ Context classified as: {result.context}")


def test_structural_agent_structured_output(prepared_state):
    """Test that structural agent returns a valid DimensionScore."""
    prepared_state.context = "internal_team"
    result = score_structural_balance(prepared_state)
    
    assert "dimension_scores" in result
    assert "structural_balance" in result["dimension_scores"]
    score = result["dimension_scores"]["structural_balance"]
    
    # Verify it's a DimensionScore
    assert isinstance(score, DimensionScore)
    
    # Verify required fields
    assert score.dimension_id == "structural_balance"
    assert score.label == "Structural Balance & Inclusivity"
    assert 1 <= score.score_1_to_5 <= 5
    assert isinstance(score.explanation, str)
    assert len(score.explanation) > 0
    assert isinstance(score.flags, list)
    
    print(f"\n✅ Structural balance score: {score.score_1_to_5}/5")
    print(f"  Explanation: {score.explanation[:100]}...")


def test_semantic_agent_structured_output(prepared_state):
    """Test that semantic agent returns a valid DimensionScore."""
    prepared_state.context = "internal_team"
    result = score_semantic_coherence(prepared_state)
    
    assert "dimension_scores" in result
    assert "semantic_coherence" in result["dimension_scores"]
    score = result["dimension_scores"]["semantic_coherence"]
    
    assert isinstance(score, DimensionScore)
    assert score.dimension_id == "semantic_coherence"
    assert 1 <= score.score_1_to_5 <= 5
    assert len(score.explanation) > 0
    
    print(f"\n✅ Semantic coherence score: {score.score_1_to_5}/5")


def test_affective_agent_structured_output(prepared_state):
    """Test that affective agent returns a valid DimensionScore."""
    prepared_state.context = "internal_team"
    result = score_affective_safety(prepared_state)
    
    assert "dimension_scores" in result
    assert "affective_safety" in result["dimension_scores"]
    score = result["dimension_scores"]["affective_safety"]
    
    assert isinstance(score, DimensionScore)
    assert score.dimension_id == "affective_safety"
    assert 1 <= score.score_1_to_5 <= 5
    
    print(f"\n✅ Affective safety score: {score.score_1_to_5}/5")


def test_aggregator_with_multiple_scores(prepared_state):
    """Test that aggregator produces valid CommunicationHealth."""
    # Add some dimension scores
    prepared_state.context = "internal_team"
    prepared_state.dimension_scores = {
        "structural_balance": DimensionScore(
            dimension_id="structural_balance",
            label="Structural Balance & Inclusivity",
            score_1_to_5=4,
            explanation="Good participation balance",
        ),
        "semantic_coherence": DimensionScore(
            dimension_id="semantic_coherence",
            label="Semantic Coherence",
            score_1_to_5=4,
            explanation="Clear shared understanding",
        ),
        "affective_safety": DimensionScore(
            dimension_id="affective_safety",
            label="Affective Safety",
            score_1_to_5=5,
            explanation="Respectful and supportive",
        ),
        "responsivity": DimensionScore(
            dimension_id="responsivity",
            label="Responsivity",
            score_1_to_5=4,
            explanation="Good listening",
        ),
        "clarity_actionability": DimensionScore(
            dimension_id="clarity_actionability",
            label="Clarity",
            score_1_to_5=4,
            explanation="Clear next steps",
        ),
        "risk_conflict": DimensionScore(
            dimension_id="risk_conflict",
            label="Risk/Conflict",
            score_1_to_5=4,
            explanation="Constructive disagreement",
        ),
    }
    
    result = aggregate_scores(prepared_state)
    
    assert "health" in result
    health = result["health"]
    
    # Verify structure
    assert 1 <= health.overall_score_1_to_5 <= 5
    assert len(health.summary) > 0
    assert len(health.dimensions) == 6
    assert isinstance(health.global_flags, list)
    
    print(f"\n✅ Overall health score: {health.overall_score_1_to_5}/5")
    print(f"  Summary: {health.summary[:100]}...")


@pytest.mark.slow
def test_full_workflow_end_to_end(sample_conversation):
    """Test the complete workflow from conversation to health assessment.
    
    This test runs the full LangGraph workflow with all agents.
    It may take 30-60 seconds to complete.
    """
    print("\n🔄 Running full workflow (this may take 30-60 seconds)...")
    
    result = analyze_conversation(
        sample_conversation,
        thread_id="integration-test-001"
    )
    
    # Verify all steps completed
    assert result.normalized_text is not None
    assert result.heuristics is not None
    assert result.context is not None
    assert len(result.dimension_scores) == 6
    assert result.health is not None
    
    # Verify health assessment
    health = result.health
    assert 1 <= health.overall_score_1_to_5 <= 5
    assert len(health.summary) > 0
    assert len(health.dimensions) == 6
    
    # Verify all dimensions are present
    dimension_ids = {d.dimension_id for d in health.dimensions}
    expected_ids = {
        "structural_balance",
        "semantic_coherence",
        "affective_safety",
        "responsivity",
        "clarity_actionability",
        "risk_conflict",
    }
    assert dimension_ids == expected_ids
    
    # Print results
    print("\n✅ FULL WORKFLOW COMPLETED SUCCESSFULLY")
    print("=" * 80)
    print(f"Overall Score: {health.overall_score_1_to_5}/5")
    print(f"Context: {result.context}")
    print("\nSummary:")
    print(health.summary)
    print("\nDimension Scores:")
    for dim in health.dimensions:
        print(f"  • {dim.label}: {dim.score_1_to_5}/5")
    print("=" * 80)


def test_structured_output_validation():
    """Test that structured outputs conform to Pydantic schemas."""
    # This tests the schema itself, not the LLM
    score = DimensionScore(
        dimension_id="structural_balance",
        label="Test",
        score_1_to_5=3,
        explanation="Test explanation",
        flags=["test_flag"],
    )
    
    # Verify serialization works
    json_str = score.model_dump_json()
    assert "structural_balance" in json_str
    
    # Verify deserialization works
    score_copy = DimensionScore.model_validate_json(json_str)
    assert score_copy.dimension_id == score.dimension_id
    assert score_copy.score_1_to_5 == score.score_1_to_5
    
    print("✓ Pydantic structured output validation working")


if __name__ == "__main__":
    # Allow running this file directly for manual testing
    pytest.main([__file__, "-v", "-s"])
