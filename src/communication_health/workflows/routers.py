"""Conditional routing functions for the graph."""

from typing import Literal

from communication_health.workflows.state import GraphState


def should_run_dimension_agents(state: GraphState) -> bool:
    """
    Determine if dimension agents should run.
    
    Args:
        state: Current graph state
        
    Returns:
        True if dimension agents should run
    """
    # Always run dimension agents if we have normalized text
    return state.normalized_text is not None and len(state.normalized_text) > 0


def route_by_context(state: GraphState) -> Literal["standard", "skip"]:
    """
    Route based on conversation context.
    
    This is a placeholder for future context-specific routing.
    
    Args:
        state: Current graph state
        
    Returns:
        Routing decision
    """
    # For now, always use standard routing
    return "standard"
