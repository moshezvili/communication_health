"""Clarity and actionability agent."""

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


def score_clarity_actionability(state: GraphState) -> dict[str, Any]:
    """
    Score the clarity, focus, and actionability dimension.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with clarity_actionability score
    """
    logger.info("Scoring clarity and actionability")
    
    base_system = load_prompt("base_system.xml")
    utility_system = load_prompt("utility.xml")
    system_prompt = f"{base_system}\n\n{utility_system}"
    
    heuristics_json = state.heuristics.model_dump_json(indent=2) if state.heuristics else "{}"
    
    user_prompt = f"""# Conversation Transcript

{state.normalized_text}

# Heuristic Metrics

{heuristics_json}

# Context

{state.context or "unknown"}

# Task

Evaluate the clarity, focus, and actionability of this conversation. Return a DimensionScore with dimension_id="clarity_actionability"."""

    model = get_model_for_task("dimension_clarity_actionability")
    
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
        
        score.dimension_id = "clarity_actionability"
        score.label = "Clarity, Focus & Actionability"
        
        state.dimension_scores["clarity_actionability"] = score
        logger.info(f"Clarity/actionability score: {score.score_1_to_5}/5")
        
    except Exception as e:
        logger.error(f"Error scoring clarity/actionability: {e}")
        state.dimension_scores["clarity_actionability"] = DimensionScore(
            dimension_id="clarity_actionability",
            label="Clarity & Actionability",
            score_1_to_5=3,
            explanation="Unable to score due to error",
            flags=["error"],
        )
    
    return {"dimension_scores": state.dimension_scores}
