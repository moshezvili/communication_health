"""LangGraph workflow for communication health analysis."""

from langgraph.graph import END, StateGraph

from communication_health.agents import (
    aggregate_scores,
    classify_context,
    score_affective_safety,
    score_clarity_actionability,
    score_responsivity,
    score_risk_conflict,
    score_semantic_coherence,
    score_structural_balance,
)
from communication_health.config import get_logger
from communication_health.domain.heuristics import compute_heuristics
from communication_health.domain.normalization import normalize_conversation
from communication_health.workflows.state import GraphState

logger = get_logger(__name__)


def normalize_input(state: GraphState) -> dict:
    """
    Normalize conversation into plain text.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with normalized_text
    """
    logger.info(f"Normalizing conversation {state.conversation.id}")
    normalized_text = normalize_conversation(state.conversation)
    return {"normalized_text": normalized_text}


def compute_heuristics_node(state: GraphState) -> dict:
    """
    Compute heuristic features from conversation.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with heuristics
    """
    logger.info("Computing heuristics")
    heuristics = compute_heuristics(state.conversation)
    return {"heuristics": heuristics}


def create_graph():
    """
    Create the LangGraph workflow for communication health analysis.
    
    Returns:
        Compiled StateGraph
    """
    # Create graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("normalize_input", normalize_input)
    workflow.add_node("compute_heuristics", compute_heuristics_node)
    workflow.add_node("classify_context", classify_context)
    
    # Dimension scoring agents (run in parallel)
    workflow.add_node("score_structural", score_structural_balance)
    workflow.add_node("score_semantic", score_semantic_coherence)
    workflow.add_node("score_affective", score_affective_safety)
    workflow.add_node("score_responsivity", score_responsivity)
    workflow.add_node("score_clarity", score_clarity_actionability)
    workflow.add_node("score_risk", score_risk_conflict)
    
    # Aggregator
    workflow.add_node("aggregate", aggregate_scores)
    
    # Define edges
    workflow.set_entry_point("normalize_input")
    workflow.add_edge("normalize_input", "compute_heuristics")
    workflow.add_edge("compute_heuristics", "classify_context")
    
    # After context classification, run all dimension agents in parallel
    workflow.add_edge("classify_context", "score_structural")
    workflow.add_edge("classify_context", "score_semantic")
    workflow.add_edge("classify_context", "score_affective")
    workflow.add_edge("classify_context", "score_responsivity")
    workflow.add_edge("classify_context", "score_clarity")
    workflow.add_edge("classify_context", "score_risk")
    
    # All dimension agents feed into aggregator
    workflow.add_edge("score_structural", "aggregate")
    workflow.add_edge("score_semantic", "aggregate")
    workflow.add_edge("score_affective", "aggregate")
    workflow.add_edge("score_responsivity", "aggregate")
    workflow.add_edge("score_clarity", "aggregate")
    workflow.add_edge("score_risk", "aggregate")
    
    # Aggregator ends the workflow
    workflow.add_edge("aggregate", END)
    

    app = workflow.compile()
    
    logger.info("Communication health graph compiled successfully")
    
    return app


def analyze_conversation(conversation, thread_id: str = "default"):
    """
    Convenience function to analyze a conversation.
    
    Args:
        conversation: Conversation object to analyze
        thread_id: Thread ID for checkpointing
        
    Returns:
        Dict with analysis results (LangGraph returns state as dict)
    """
    graph = create_graph()
    
    initial_state = GraphState(conversation=conversation)
    
    result = graph.invoke(
        initial_state,
        config={"configurable": {"thread_id": thread_id}}
    )
    
    # Convert result dict back to GraphState for convenience
    return GraphState(**result)
