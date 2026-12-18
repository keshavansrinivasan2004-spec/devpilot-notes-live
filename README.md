# QuickNotes Live (`devpilot-notes-live`)

A clean, runnable zero-dependency Python + SQLite + HTML/CSS/JS web app designed for **live, real-time testing with DevPilot**.

## Run Locally

```bash
python3 -m app.server
```

Open **`http://127.0.0.1:8090`** in your browser.

## Run Tests

```bash
pytest -v
ruff check app tests
```

## Ready-to-Run DevPilot Tasks

Connect `/Users/keshavardhans/Documents/Projects/devpilot-notes-live` in DevPilot (**Connect Repo** -> **Scan & Index**), then try any of these tasks and watch the live app & GitHub repo update after you approve & push:

1. **Stats Enhancement (Backend + Tests)**:
   > Update `NotesStore.get_stats` in `app/storage.py` to also include `high_priority_pending` (count of incomplete notes with priority `'high'`), and add unit tests in `tests/test_storage.py`.
2. **Due Date Validator (Feature + Tests)**:
   > Add `validate_due_date(date_str: str) -> str` in `app/validators.py` that allows an empty string or a valid `YYYY-MM-DD` date and raises `ValueError` otherwise, with unit tests in `tests/test_validators.py`.
3. **Clear Completed Button (UI Feature)**:
   > Add a "Clear Completed" button in `static/index.html` and `static/app.js` that deletes all completed notes via `DELETE /api/notes/{id}` and refreshes the board.
4. **Markdown Export Endpoint (API Feature)**:
   > Add a `GET /api/notes/export` endpoint in `app/server.py` returning all notes as Markdown lines (`- [x] title` or `- [ ] title`) with tests in `tests/test_api.py`.
