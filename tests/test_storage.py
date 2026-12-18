"""Unit tests for NotesStore SQLite repository."""

from __future__ import annotations

from pathlib import Path

from app.storage import NotesStore


def test_add_list_toggle_delete_note(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "test.db")
    created = store.add_note("Write report", "Finish MCA chapter 4", priority="high", tags=["mca"])
    assert created.done is False
    assert store.get_stats() == {"total": 1, "completed": 0, "pending": 1}

    toggled = store.toggle_done(created.id)
    assert toggled is not None and toggled.done is True
    assert store.get_stats() == {"total": 1, "completed": 1, "pending": 0}

    assert store.delete_note(created.id) is True
    assert store.delete_note(created.id) is False
    assert store.list_notes() == []


def test_search_and_priority_filter(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "filter.db")
    store.add_note("Deploy Docker", priority="high", tags=["ops"])
    store.add_note("Buy coffee", priority="low", tags=["personal"])

    assert len(store.list_notes(priority="high")) == 1
    assert len(store.list_notes(query="coffee")) == 1
    assert len(store.list_notes(query="ops")) == 1
