"""Serialization utilities."""

import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def save_json(obj: BaseModel, filepath: str):
    """
    Save a Pydantic model to JSON file.
    
    Args:
        obj: Pydantic model instance
        filepath: Path to save to
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(obj.model_dump_json(indent=2))


def load_json(filepath: str, model_class: type[T]) -> T:
    """
    Load a Pydantic model from JSON file.
    
    Args:
        filepath: Path to load from
        model_class: Pydantic model class
        
    Returns:
        Model instance
    """
    path = Path(filepath)
    data = json.loads(path.read_text())
    return model_class(**data)


def to_dict(obj: BaseModel) -> dict:
    """Convert Pydantic model to dict."""
    return obj.model_dump()


def from_dict(data: dict, model_class: type[T]) -> T:
    """Create Pydantic model from dict."""
    return model_class(**data)
