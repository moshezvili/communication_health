"""Risk and conflict handling agent."""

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


def score_risk_conflict(state: GraphState) -> dict[str, Any]:
    """
    Score the risk, conflict, and misalignment dimension.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with risk_conflict score
    """
    logger.info("Scoring risk and conflict handling")
    
    base_system = load_prompt("base_system.xml")
    risk_system = load_prompt("risk_conflict.xml")
    system_prompt = f"{base_system}\n\n{risk_system}"
    
    heuristics_json = state.heuristics.model_dump_json(indent=2) if state.heuristics else "{}"
    
    user_prompt = f"""# Conversation Transcript

{state.normalized_text}

# Heuristic Metrics

{heuristics_json}

# Context

{state.context or "unknown"}

# Task

Evaluate how risk, conflict, and misalignment are surfaced and handled in this conversation. Return a DimensionScore with dimension_id="risk_conflict"."""

    model = get_model_for_task("dimension_risk_conflict")
    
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
        
        score.dimension_id = "risk_conflict"
        score.label = "Risk, Conflict & Misalignment"
        
        state.dimension_scores["risk_conflict"] = score
        logger.info(f"Risk/conflict score: {score.score_1_to_5}/5")
        
    except Exception as e:
        logger.error(f"Error scoring risk/conflict: {e}")
        state.dimension_scores["risk_conflict"] = DimensionScore(
            dimension_id="risk_conflict",
            label="Risk & Conflict Signals",
            score_1_to_5=3,
            explanation="Unable to score due to error",
            flags=["error"],
        )
    
    return {"dimension_scores": state.dimension_scores}
