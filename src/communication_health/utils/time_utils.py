"""Time utilities."""

from datetime import datetime, timezone


def now_utc() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(timezone.utc)


def format_timestamp(dt: datetime | None, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime as string.
    
    Args:
        dt: Datetime to format
        fmt: Format string
        
    Returns:
        Formatted string, or "N/A" if dt is None
    """
    if dt is None:
        return "N/A"
    return dt.strftime(fmt)


def parse_timestamp(timestamp_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """
    Parse timestamp string to datetime.
    
    Args:
        timestamp_str: Timestamp string
        fmt: Format string
        
    Returns:
        Datetime object
    """
    return datetime.strptime(timestamp_str, fmt)
