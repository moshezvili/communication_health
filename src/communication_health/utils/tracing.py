"""Tracing and logging utilities."""

import functools
import time
from collections.abc import Callable

from communication_health.config import get_logger

logger = get_logger(__name__)


def trace_execution(func: Callable) -> Callable:
    """
    Decorator to trace function execution time.
    
    Args:
        func: Function to trace
        
    Returns:
        Wrapped function
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        func_name = f"{func.__module__}.{func.__name__}"
        
        logger.debug(f"Starting {func_name}")
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.debug(f"Completed {func_name} in {elapsed:.2f}s")
            return result
        
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"Failed {func_name} after {elapsed:.2f}s: {e}")
            raise
    
    return wrapper


class Timer:
    """Context manager for timing code blocks."""

    def __init__(self, name: str):
        self.name = name
        self.start_time = None
        self.elapsed = None
    
    def __enter__(self):
        self.start_time = time.time()
        logger.debug(f"Starting timer: {self.name}")
        return self
    
    def __exit__(self, *args):
        if self.start_time is not None:
            self.elapsed = time.time() - self.start_time
            logger.debug(f"Timer {self.name}: {self.elapsed:.2f}s")
