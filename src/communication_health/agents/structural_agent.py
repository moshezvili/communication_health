"""Structural balance agent."""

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


def score_structural_balance(state: GraphState) -> dict[str, Any]:
    """
    Score the structural balance and inclusivity dimension.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with structural_balance score
    """
    logger.info("Scoring structural balance")
    
    # Load prompts
    base_system = load_prompt("base_system.xml")
    structural_system = load_prompt("structural.xml")
    system_prompt = f"{base_system}\n\n{structural_system}"
    
    # Build user message with transcript and heuristics
    heuristics_json = state.heuristics.model_dump_json(indent=2) if state.heuristics else "{}"
    
    user_prompt = f"""# Conversation Transcript

{state.normalized_text}

# Heuristic Metrics

{heuristics_json}

# Context

{state.context or "unknown"}

# Task

Evaluate the structural balance and inclusivity of this conversation. Return a DimensionScore with dimension_id="structural_balance"."""

    model = get_model_for_task("dimension_structural_balance")
    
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
        
        # Ensure dimension_id is correct
        score.dimension_id = "structural_balance"
        score.label = "Structural Balance & Inclusivity"
        
        state.dimension_scores["structural_balance"] = score
        logger.info(f"Structural balance score: {score.score_1_to_5}/5")
        
    except Exception as e:
        logger.error(f"Error scoring structural balance: {e}")
        # Create a fallback score
        state.dimension_scores["structural_balance"] = DimensionScore(
            dimension_id="structural_balance",
            label="Structural Balance & Inclusivity",
            score_1_to_5=3,
            explanation="Unable to score due to error",
            flags=["error"],
        )
    
    return {"dimension_scores": state.dimension_scores}

