"""API handler dispatcher tests for QuickNotes Live."""

from __future__ import annotations

from pathlib import Path

from app.server import handle_api_request
from app.storage import NotesStore


def test_api_crud_lifecycle(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "api.db")

    status, health = handle_api_request(store, "GET", "/health", {})
    assert status == 200 and health["status"] == "ok"

    status, created = handle_api_request(
        store,
        "POST",
        "/api/notes",
        {},
        {"title": "Test DevPilot", "priority": "high", "tags": "lab"},
    )
    assert status == 201
    note_id = created["id"]

    status, listing = handle_api_request(store, "GET", "/api/notes", {"q": ["DevPilot"]})
    assert status == 200 and len(listing["items"]) == 1

    status, toggled = handle_api_request(store, "PATCH", f"/api/notes/{note_id}/toggle", {})
    assert status == 200 and toggled["done"] is True

    status, deleted = handle_api_request(store, "DELETE", f"/api/notes/{note_id}", {})
    assert status == 200 and deleted["deleted"] is True

    status, missing = handle_api_request(store, "DELETE", f"/api/notes/{note_id}", {})
    assert status == 404 and "error" in missing


def test_api_rejects_invalid_payload(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "invalid.db")
    status, err = handle_api_request(store, "POST", "/api/notes", {}, {"title": "   "})
    assert status == 400 and "error" in err
