"""Context router agent for classifying conversation context."""

from pathlib import Path
from typing import Any

from communication_health.config import get_logger
from communication_health.llm import chat_completion, get_model_for_task
from communication_health.workflows.state import GraphState

logger = get_logger(__name__)


def load_prompt(filename: str) -> str:
    """Load a prompt file from the prompts directory."""
    prompts_dir = Path(__file__).parent.parent / "llm" / "prompts"
    prompt_path = prompts_dir / filename
    return prompt_path.read_text()


def classify_context(state: GraphState) -> dict[str, Any]:
    """
    Classify the conversation context.
    
    This is a lightweight classification to help dimension agents adjust their assessments.
    
    Args:
        state: Current graph state
        
    Returns:
        Dict with context field
    """
    logger.info("Classifying conversation context")
    
    # Build a simple prompt for context classification
    system_prompt = """You are a conversation analyst. Classify the following conversation into one of these contexts:

- internal_team: Team meeting, standup, planning session
- sales_call: Sales conversation with prospect or customer
- support: Customer support interaction
- executive: Executive or leadership meeting
- customer_feedback: Customer feedback or interview
- performance_review: Performance review or 1-on-1
- unknown: Cannot determine context

Respond with ONLY the context label, nothing else."""

    user_prompt = f"""Conversation metadata:
Type: {state.conversation.channel_type}
Participants: {len(set(turn.speaker for turn in state.conversation.turns))}
Total turns: {len(state.conversation.turns)}

First few turns:
{state.normalized_text[:1000] if state.normalized_text else ''}

Context:"""

    model = get_model_for_task("context_classification")
    
    try:
        response = chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model,
            temperature=0.3,
            max_tokens=20,
        )
        
        context = response.strip().lower()
        
        # Validate the context
        valid_contexts = [
            "internal_team",
            "sales_call",
            "support",
            "executive",
            "customer_feedback",
            "performance_review",
            "unknown",
        ]
        
        if context not in valid_contexts:
            context = "unknown"
        
        logger.info(f"Classified context as: {context}")
        
    except Exception as e:
        logger.error(f"Error classifying context: {e}")
        context = "unknown"
    
    return {"context": context}

