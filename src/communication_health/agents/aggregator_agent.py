"""Aggregator agent that synthesizes dimension scores into overall health."""

from pathlib import Path
from typing import Any

from communication_health.config import get_logger
from communication_health.domain.models import CommunicationHealth
from communication_health.llm import get_model_for_task, structured_completion
from communication_health.workflows.state import GraphState

logger = get_logger(__name__)


def load_prompt(filename: str) -> str:
    """Load a prompt file from the prompts directory."""
    prompts_dir = Path(__file__).parent.parent / "llm" / "prompts"
    prompt_path = prompts_dir / filename
    return prompt_path.read_text()


def aggregate_scores(state: GraphState) -> dict[str, Any]:
    """
    Aggregate dimension scores into overall communication health.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with health field set
    """
    logger.info("Aggregating dimension scores")
    
    # Ensure all dimensions are scored
    required_dimensions = [
        "structural_balance",
        "semantic_coherence",
        "affective_safety",
        "responsivity",
        "clarity_actionability",
        "risk_conflict",
    ]
    
    missing = [dim for dim in required_dimensions if dim not in state.dimension_scores]
    if missing:
        logger.warning(f"Missing dimension scores: {missing}")
    
    base_system = load_prompt("base_system.xml")
    aggregator_system = load_prompt("aggregator.xml")
    system_prompt = f"{base_system}\n\n{aggregator_system}"
    
    # Build dimension scores JSON
    dimensions_data = []
    for dim_id in required_dimensions:
        if dim_id in state.dimension_scores:
            score = state.dimension_scores[dim_id]
            dimensions_data.append(score.model_dump())
    
    heuristics_json = state.heuristics.model_dump_json(indent=2) if state.heuristics else "{}"
    
    user_prompt = f"""# Dimension Scores

```json
{CommunicationHealth.model_json_schema()}
```

Scores:
```json
{[d for d in dimensions_data]}
```

# Heuristic Metrics

{heuristics_json}

# Context

{state.context or "unknown"}

# Task

Synthesize these dimension scores into an overall CommunicationHealth assessment. Compute the weighted average score, write a summary, and add global flags as appropriate."""

    model = get_model_for_task("aggregator")
    
    try:
        # Note: We need to pass the dimension scores explicitly
        # Create a custom message that includes them
        health = structured_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model,
            response_format=CommunicationHealth,
            temperature=0.7,
        )
        
        # Ensure dimensions list is populated with actual DimensionScore objects
        health.dimensions = [state.dimension_scores[dim_id] for dim_id in required_dimensions if dim_id in state.dimension_scores]
        
        state.health = health
        logger.info(f"Overall communication health score: {health.overall_score_1_to_5}/5")
        
    except Exception as e:
        logger.error(f"Error aggregating scores: {e}")
        # Create a simple fallback aggregation
        scores = [score.score_1_to_5 for score in state.dimension_scores.values()]
        avg_score = round(sum(scores) / len(scores)) if scores else 3
        
        state.health = CommunicationHealth(
            overall_score_1_to_5=avg_score,
            summary="Unable to generate detailed summary due to error",
            dimensions=list(state.dimension_scores.values()),
            global_flags=["error"],
        )
    
    return {"health": state.health}

