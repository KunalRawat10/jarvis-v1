import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from core.notes.manager import NotesManager, notes_manager
from core.skills.notes import notes_skill
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.router import handle_request


@pytest.fixture(autouse=True)
def isolated_notes_dir(tmp_path, monkeypatch):
    """Ensure all note tests run in an isolated temporary directory."""
    monkeypatch.setenv("NOTES_DIR", str(tmp_path))
    notes_manager.notes_dir = tmp_path
    notes_manager.reset_active_note()
    yield tmp_path
    notes_manager.reset_active_note()


def test_notes_manager_lifecycle(isolated_notes_dir):
    tmp_path = isolated_notes_dir
    mgr = notes_manager

    # 1. Create note
    res_create = mgr.create_note("ShoppingTest")
    assert "created" in res_create.lower()
    assert (tmp_path / "ShoppingTest.md").exists()
    assert mgr.get_active_note() == "ShoppingTest"

    # 2. Append to note
    res_append = mgr.append_note("ShoppingTest", "Milk, Eggs")
    assert "updated" in res_append.lower()
    assert mgr.get_active_note() == "ShoppingTest"

    # 3. Read note
    content = mgr.read_note("ShoppingTest")
    assert "Milk, Eggs" in content
    assert mgr.get_active_note() == "ShoppingTest"

    # 4. Open note (mocked startfile)
    with patch("os.startfile") as mock_startfile:
        res_open = mgr.open_note("ShoppingTest")
        assert "opening shoppingtest note" in res_open.lower()
        mock_startfile.assert_called_once()

    # 5. List notes
    note_list = mgr.list_notes()
    assert "ShoppingTest" in note_list

    # 6. Delete note
    res_delete = mgr.delete_note("ShoppingTest")
    assert "deleted" in res_delete.lower()
    assert not (tmp_path / "ShoppingTest.md").exists()
    assert mgr.get_active_note() is None


def test_note_natural_language_creation_and_contextual_writing(isolated_notes_dir):
    tmp_path = isolated_notes_dir

    # User: "Create a note called test"
    res1 = notes_skill.handle("Create a note called test")
    assert "created note 'test'" in res1.lower()
    assert (tmp_path / "test.md").exists()
    assert notes_manager.get_active_note() == "test"

    # User: "Write my name inside it"
    with patch.object(notes_skill, "_resolve_user_name_if_requested", return_value="Kunal"):
        res2 = notes_skill.handle("Write my name inside it")
        assert "updated note 'test'" in res2.lower()
        assert "Kunal" in (tmp_path / "test.md").read_text(encoding="utf-8")

    # User: "Add grocery items to it"
    res3 = notes_skill.handle("Add grocery items to it")
    assert "updated note 'test'" in res3.lower()
    content = (tmp_path / "test.md").read_text(encoding="utf-8")
    assert "grocery items" in content

    # User: "Open the test note"
    with patch("os.startfile") as mock_startfile:
        res4 = notes_skill.handle("Open the test note")
        assert "opening test note" in res4.lower()
        mock_startfile.assert_called_once()

    # User: "What is inside test note?"
    res5 = notes_skill.handle("What is inside test note?")
    assert "Kunal" in res5
    assert "grocery items" in res5


def test_write_inside_it_without_active_note():
    notes_manager.reset_active_note()
    res = notes_skill.handle("Write my name inside it")
    assert "no active note is selected" in res.lower()


def test_notes_skill_router_dispatch(isolated_notes_dir):
    tmp_path = isolated_notes_dir

    handled, reply = handle_request("Create a note named meeting")
    assert handled is True
    assert "created note 'meeting'" in reply.lower()
    assert (tmp_path / "meeting.md").exists()

    handled2, reply2 = handle_request("Write discussion points inside it")
    assert handled2 is True
    assert "updated note 'meeting'" in reply2.lower()
    assert "discussion points" in (tmp_path / "meeting.md").read_text(encoding="utf-8")


def test_notes_manager_isolation_prevents_repository_pollution():
    """Verify notes/ directory in repo is not polluted."""
    repo_notes = Path("notes")
    assert not (repo_notes / "ShoppingTest.md").exists()
    assert not (repo_notes / "meeting.md").exists()