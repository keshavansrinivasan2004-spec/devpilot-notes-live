def test_add_list_toggle_delete_note(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "test.db")
    created = store.add_note("Write report", "Finish MCA chapter 4", priority="high", tags=["mca"])
    assert created.done is False
    
    # Initial state check
    stats_initial = store.get_stats()
    assert stats_initial == {"total": 1, "completed": 0, "pending": 1, "high_priority_pending": 1}

    toggled = store.toggle_done(created.id)
    assert toggled is not None and toggled.done is True
    
    # After toggling to done
    stats_after_toggle = store.get_stats()
    assert stats_after_toggle == {"total": 1, "completed": 1, "pending": 0, "high_priority_pending": 0}

    assert store.delete_note(created.id) is True
    assert store.delete_note(created.id) is False
    assert store.list_notes() == []


def test_search_and_priority_filter(tmp_path: Path) -> None:
    store = NotesStore(tmp_path / "filter.db")
    # Add a high priority note that is pending
    store.add_note("Deploy Docker", "Need to deploy", priority="high", tags=["ops"])
    # Add a low priority note
    store.add_note("Buy coffee", "Need coffee", priority="low", tags=["personal"])
    # Add another high priority note that is done
    done_note = store.add_note("Review PR", "Review code", priority="high", tags=["code"])
    store.toggle_done(done_note.id)

    # Check stats before filtering
    stats_initial = store.get_stats()
    assert stats_initial["total"] == 3
    assert stats_initial["completed"] == 1
    assert stats_initial["pending"] == 2
    assert stats_initial["high_priority_pending"] == 1 # Only 'Deploy Docker' is pending high priority

    assert len(store.list_notes(priority="high")) == 2
    assert len(store.list_notes(query="coffee")) == 1
    assert len(store.list_notes(query="ops")) == 1
