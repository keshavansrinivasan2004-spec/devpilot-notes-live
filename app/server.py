"""Lightweight zero-dependency HTTP server for QuickNotes Live."""

from __future__ import annotations

import json
import mimetypes
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from app.storage import NotesStore

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def handle_api_request(
    store: NotesStore,
    method: str,
    path: str,
    query: dict[str, list[str]],
    body: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Pure API dispatcher shared by the HTTP server and automated Pytest suite."""
    if method == "GET" and path == "/health":
        return HTTPStatus.OK, {"status": "ok", "service": "devpilot-notes-live"}

    if method == "GET" and path == "/api/stats":
        return HTTPStatus.OK, store.get_stats()

    if method == "GET" and path == "/api/notes":
        q = (query.get("q") or [""])[0]
        priority = (query.get("priority") or [""])[0]
        try:
            notes = [n.to_dict() for n in store.list_notes(query=q, priority=priority)]
            return HTTPStatus.OK, {"items": notes, "stats": store.get_stats()}
        except ValueError as exc:
            return HTTPStatus.BAD_REQUEST, {"error": str(exc)}

    if method == "POST" and path == "/api/notes":
        payload = body or {}
        try:
            note = store.add_note(
                title=str(payload.get("title", "")),
                body=str(payload.get("body", "")),
                priority=str(payload.get("priority", "medium")),
                tags=payload.get("tags"),
            )
            return HTTPStatus.CREATED, note.to_dict()
        except ValueError as exc:
            return HTTPStatus.BAD_REQUEST, {"error": str(exc)}

    if method == "PATCH" and path.startswith("/api/notes/") and path.endswith("/toggle"):
        note_id = path.removeprefix("/api/notes/").removesuffix("/toggle").strip("/")
        updated = store.toggle_done(note_id)
        if updated is None:
            return HTTPStatus.NOT_FOUND, {"error": "Note not found"}
        return HTTPStatus.OK, updated.to_dict()

    if method == "DELETE" and path.startswith("/api/notes/"):
        note_id = path.removeprefix("/api/notes/").strip("/")
        deleted = store.delete_note(note_id)
        if not deleted:
            return HTTPStatus.NOT_FOUND, {"error": "Note not found"}
        return HTTPStatus.OK, {"deleted": True, "id": note_id}

    return HTTPStatus.NOT_FOUND, {"error": f"Unknown route: {method} {path}"}


def create_handler(store: NotesStore) -> type[BaseHTTPRequestHandler]:
    """Bind a NotesStore instance to a BaseHTTPRequestHandler subclass."""

    class NotesHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, data: dict[str, Any]) -> None:
            raw = json.dumps(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _send_static(self, rel_path: str) -> None:
            target = (STATIC_DIR / rel_path).resolve()
            if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return
            mime, _ = mimetypes.guess_type(target.name)
            content = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime or "application/octet-stream")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def _dispatch(self, method: str) -> None:
            parsed = urlparse(self.path)
            if method == "GET" and parsed.path in {"/", "/index.html"}:
                self._send_static("index.html")
                return
            if method == "GET" and parsed.path.startswith("/static/"):
                self._send_static(parsed.path.removeprefix("/static/"))
                return

            body: dict[str, Any] | None = None
            length = int(self.headers.get("Content-Length") or "0")
            if length > 0:
                try:
                    body = json.loads(self.rfile.read(length).decode("utf-8"))
                except json.JSONDecodeError:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
                    return

            status, data = handle_api_request(
                store, method, parsed.path, parse_qs(parsed.query), body
            )
            self._send_json(status, data)

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        def do_PATCH(self) -> None:
            self._dispatch("PATCH")

        def do_DELETE(self) -> None:
            self._dispatch("DELETE")

        def log_message(self, format: str, *args: Any) -> None:
            return

    return NotesHandler


def run_server(host: str = "127.0.0.1", port: int = 8090, db_path: str = "notes.db") -> None:
    """Start the QuickNotes Live web server."""
    store = NotesStore(db_path)
    if store.get_stats()["total"] == 0:
        store.add_note(
            "Connect this repo in DevPilot",
            "Add /Users/keshavardhans/Documents/Projects/devpilot-notes-live in DevPilot.",
            priority="high",
            tags=["devpilot", "demo"],
        )
        store.add_note(
            "Try a live DevPilot feature task",
            "Ask DevPilot to add high_priority_pending to NotesStore.get_stats.",
            priority="medium",
            tags=["feature"],
        )
    server = ThreadingHTTPServer((host, port), create_handler(store))
    print(f"QuickNotes Live running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server(
        host=os.getenv("NOTES_HOST", "127.0.0.1"),
        port=int(os.getenv("NOTES_PORT", "8090")),
        db_path=os.getenv("NOTES_DB", "notes.db"),
    )
