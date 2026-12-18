"""Input validators for notes."""

from __future__ import annotations

import re
from datetime import datetime

VALID_PRIORITIES = frozenset(["low", "medium", "high"])
VALID_DATES = frozenset([
    "%Y-%m-%d",
])


def validate_priority(priority: str) -> str:
    """Normalize and validate note priority level."""
    cleaned = (priority or "medium").strip().lower()
    if cleaned not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(VALID_PRIORITIES)}")
    return cleaned


def validate_title(title: str) -> str:
    """Trim and validate a note title (1..120 chars)."""
    cleaned = title.strip()
    if not cleaned:
        raise ValueError("Title cannot be empty")
    if len(cleaned) > 120:
        raise ValueError("Title must be 120 characters or fewer")
    return cleaned


def validate_due_date(date_str: str) -> str:
    """Validate and normalize due date in YYYY-MM-DD format."""
    if not date_str.strip():
        return ""
    
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return date_str
    except ValueError:
        raise ValueError("Invalid date format")


def validate_tags(tags) -> list:
    """Deduplicate and normalize tags to lowercase."""
    if not tags:
        return []
    
    result = set()
    for tag in tags:
        if isinstance(tag, str):
            cleaned = tag.strip().lower()
            if cleaned:
                result.add(cleaned)
    return sorted(result)
