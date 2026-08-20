import pytest
from pathlib import Path
from core.notes.manager import NotesManager


def test_notes_manager(tmp_path):
    mgr = NotesManager()
    mgr.notes_dir = tmp_path

    # 1. Create note
    res_create = mgr.create_note("ShoppingTest")
    assert "created" in res_create.lower()
    assert (tmp_path / "ShoppingTest.md").exists()

    # 2. Append to note
    res_append = mgr.append_note("ShoppingTest", "Milk, Eggs")
    assert "updated" in res_append.lower()

    # 3. Read note
    content = mgr.read_note("ShoppingTest")
    assert "Milk, Eggs" in content

    # 4. List notes
    note_list = mgr.list_notes()
    assert "ShoppingTest" in note_list

    # 5. Delete note
    res_delete = mgr.delete_note("ShoppingTest")
    assert "deleted" in res_delete.lower()
    assert not (tmp_path / "ShoppingTest.md").exists()


def test_notes_manager_isolation_prevents_repository_pollution():
    """Verify notes/ directory in repo is not polluted."""
    repo_notes = Path("notes")
    assert not (repo_notes / "ShoppingTest.md").exists()