"""Unit tests for input validators."""

from __future__ import annotations

import pytest

from app.validators import validate_priority, validate_tags, validate_title


def test_validate_title_trims_and_rejects_empty() -> None:
    assert validate_title("  Hello World  ") == "Hello World"
    with pytest.raises(ValueError, match="empty"):
        validate_title("   ")
    with pytest.raises(ValueError, match="120"):
        validate_title("a" * 121)


def test_validate_priority_normalizes_and_validates() -> None:
    assert validate_priority("HIGH") == "high"
    assert validate_priority("") == "medium"
    with pytest.raises(ValueError, match="Priority"):
        validate_priority("urgent")


def test_validate_tags_deduplicates_and_limits() -> None:
    assert validate_tags("Demo, devpilot, DEMO,  ") == ["demo", "devpilot"]
    assert validate_tags(None) == []
    assert len(validate_tags(["t1", "t2", "t3", "t4", "t5", "t6", "t7"])) == 6
