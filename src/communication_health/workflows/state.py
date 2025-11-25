"""Graph state definition for LangGraph workflow."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from communication_health.domain.models import (
    CommunicationHealth,
    Conversation,
    DimensionScore,
    HeuristicFeatures,
)


def merge_dimension_scores(left: dict[str, DimensionScore], right: dict[str, DimensionScore]) -> dict[str, DimensionScore]:
    """Merge dimension scores from multiple agents."""
    result = left.copy()
    result.update(right)
    return result


class GraphState(BaseModel):
    """State passed between nodes in the LangGraph workflow."""
    
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # Input
    conversation: Conversation
    
    # Intermediate artifacts
    normalized_text: str | None = None
    heuristics: HeuristicFeatures | None = None
    context: str | None = None
    
    # Dimension scores (keyed by dimension_id) - annotated for parallel updates
    dimension_scores: Annotated[dict[str, DimensionScore], merge_dimension_scores] = Field(default_factory=dict)
    
    # Final output
    health: CommunicationHealth | None = None

