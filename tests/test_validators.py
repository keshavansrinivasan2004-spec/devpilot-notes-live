"""Unit tests for input validators."""

from __future__ import annotations

import pytest

from app.validators import validate_priority, validate_tags, validate_title, validate_due_date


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


def test_validate_due_date_accepts_empty_and_whitespace() -> None:
    assert validate_due_date("") == ""
    assert validate_due_date("   ") == ""
    assert validate_due_date("\t\n  ") == ""


def test_validate_due_date_accepts_valid_dates() -> None:
    assert validate_due_date("2023-01-01") == "2023-01-01"
    assert validate_due_date("2023-12-31") == "2023-12-31"
    assert validate_due_date("2024-02-29") == "2024-02-29"


def test_validate_due_date_rejects_invalid_formats() -> None:
    with pytest.raises(ValueError, match="Invalid date format"):
        validate_due_date("2026-13-45")
    with pytest.raises(ValueError, match="Invalid date format"):
        validate_due_date("01-01-2023")
    with pytest.raises(ValueError, match="Invalid date format"):
        validate_due_date("2023/01/01")


def test_validate_tags_deduplicates_and_limits() -> None:
    assert validate_tags("Demo, devpilot, DEMO,  ") == ["demo", "devpilot"]
    assert validate_tags(None) == []
    assert len(validate_tags(["t1", "t2", "t3", "t4", "t5", "t6", "t7"])) == 6
