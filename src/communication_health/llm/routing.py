"""Model routing logic for different tasks."""

from communication_health.config import settings

# Model assignments per task
MODEL_FOR_TASK: dict[str, str] = {
    "context_classification": settings.DEFAULT_MODEL,
    "dimension_structural_balance": settings.DEFAULT_MODEL,
    "dimension_semantic_coherence": settings.DEFAULT_MODEL,
    "dimension_affective_safety": "gpt-4o",
    "dimension_responsivity": settings.DEFAULT_MODEL,
    "dimension_clarity_actionability": settings.DEFAULT_MODEL,
    "dimension_risk_conflict": "gpt-4o",
    "aggregator": settings.AGGREGATOR_MODEL,
}


def get_model_for_task(task_name: str) -> str:
    """
    Get the appropriate model for a given task.
    
    Args:
        task_name: The task identifier
        
    Returns:
        Model name to use
    """
    return MODEL_FOR_TASK.get(task_name, settings.DEFAULT_MODEL)


def update_model_for_task(task_name: str, model_name: str):
    """
    Update the model assignment for a specific task.
    
    Args:
        task_name: The task identifier
        model_name: The new model name
    """
    MODEL_FOR_TASK[task_name] = model_name
