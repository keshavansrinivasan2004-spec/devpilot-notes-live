"""Input validation helpers for QuickNotes Live."""

from __future__ import annotations

VALID_PRIORITIES: tuple[str, ...] = ("low", "medium", "high")


def validate_title(title: str) -> str:
    """Trim and validate a note title (1..120 chars)."""
    cleaned = title.strip()
    if not cleaned:
        raise ValueError("Title cannot be empty")
    if len(cleaned) > 120:
        raise ValueError("Title must be 120 characters or fewer")
    return cleaned


def validate_priority(priority: str) -> str:
    """Normalize and validate note priority level."""
    cleaned = (priority or "medium").strip().lower()
    if cleaned not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(VALID_PRIORITIES)}")
    return cleaned


def validate_tags(tags: list[str] | str | None) -> list[str]:
    """Normalize comma-separated or list tags into unique lowercase tokens."""
    if tags is None:
        return []
    raw_items = tags.split(",") if isinstance(tags, str) else list(tags)
    seen: list[str] = []
    for item in raw_items:
        tag = str(item).strip().lower()
        if tag and len(tag) <= 24 and tag not in seen:
            seen.append(tag)
    return seen[:6]
