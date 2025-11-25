"""Affective safety agent."""

from pathlib import Path
from typing import Any

from communication_health.config import get_logger
from communication_health.domain.models import DimensionScore
from communication_health.llm import get_model_for_task, structured_completion
from communication_health.workflows.state import GraphState

logger = get_logger(__name__)


def load_prompt(filename: str) -> str:
    """Load a prompt file from the prompts directory."""
    prompts_dir = Path(__file__).parent.parent / "llm" / "prompts"
    prompt_path = prompts_dir / filename
    return prompt_path.read_text()


def score_affective_safety(state: GraphState) -> dict[str, Any]:
    """
    Score the affective safety and respect dimension.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with affective_safety score
    """
    logger.info("Scoring affective safety")
    
    base_system = load_prompt("base_system.xml")
    affective_system = load_prompt("affective.xml")
    system_prompt = f"{base_system}\n\n{affective_system}"
    
    heuristics_json = state.heuristics.model_dump_json(indent=2) if state.heuristics else "{}"
    
    user_prompt = f"""# Conversation Transcript

{state.normalized_text}

# Heuristic Metrics

{heuristics_json}

# Context

{state.context or "unknown"}

# Task

Evaluate the affective safety and respect in this conversation. Return a DimensionScore with dimension_id="affective_safety"."""

    model = get_model_for_task("dimension_affective_safety")
    
    try:
        score = structured_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model,
            response_format=DimensionScore,
            temperature=0.7,
        )
        
        score.dimension_id = "affective_safety"
        score.label = "Affective Safety & Respect"
        
        state.dimension_scores["affective_safety"] = score
        logger.info(f"Affective safety score: {score.score_1_to_5}/5")
        
    except Exception as e:
        logger.error(f"Error scoring affective safety: {e}")
        state.dimension_scores["affective_safety"] = DimensionScore(
            dimension_id="affective_safety",
            label="Affective Safety & Tone",
            score_1_to_5=3,
            explanation="Unable to score due to error",
            flags=["error"],
        )
    
    return {"dimension_scores": state.dimension_scores}
