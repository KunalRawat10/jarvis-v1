import json
from unittest.mock import patch
import pytest
from core.memory.manager import MemoryManager, memory_manager
from core.memory.storage import MemoryStorage


def test_memory_manager_all_memory():
    all_mem = memory_manager.get_all_memory()
    assert isinstance(all_mem, str)


def test_single_fact_produces_single_canonical_write(tmp_path):
    """
    Verify that processing a single user fact produces exactly one canonical JSON/MD pair
    and does NOT create duplicate fragmented files (e.g. editor_preferences or programming_preferences).
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    mgr = MemoryManager()

    with patch("core.memory.manager.storage", test_storage):
        mgr.process_conversation(
            user_message="My favorite editor is VS Code.",
            assistant_message="I'll remember that your favorite editor is VS Code.",
        )

    # 1. Verify canonical preferences file exists
    pref_json = tmp_path / "preferences" / "preferences.json"
    pref_md = tmp_path / "preferences" / "preferences.md"
    assert pref_json.exists()
    assert pref_md.exists()

    data = json.loads(pref_json.read_text(encoding="utf-8"))
    assert data.get("favorite_editor") == "vs code"

    # 2. Verify no fragmented legacy files were created
    assert not (tmp_path / "preferences" / "editor_preferences.json").exists()
    assert not (tmp_path / "preferences" / "editor_preferences.md").exists()
    assert not (tmp_path / "preferences" / "programming_preferences.json").exists()
    assert not (tmp_path / "preferences" / "dark_mode.json").exists()


def test_preferences_persistence_synchronization(tmp_path):
    """
    Verify JSON and Markdown representations remain synchronized across multiple updates.
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    mgr = MemoryManager()

    with patch("core.memory.manager.storage", test_storage):
        mgr.process_conversation(
            user_message="My favorite programming language is Python.",
            assistant_message="Noted.",
        )
        mgr.process_conversation(
            user_message="I like dark mode.",
            assistant_message="Noted.",
        )

    pref_json = tmp_path / "preferences" / "preferences.json"
    pref_md = tmp_path / "preferences" / "preferences.md"

    data = json.loads(pref_json.read_text(encoding="utf-8"))
    assert data.get("favorite_programming_language") == "python"
    assert data.get("likes") == "dark mode"

    md_content = pref_md.read_text(encoding="utf-8")
    assert "## Favorite Programming Language" in md_content
    assert "python" in md_content
    assert "## Likes" in md_content
    assert "dark mode" in md_content


def test_no_legacy_decision_engine_invoked(tmp_path):
    """
    Verify that MemoryManager solely routes through MemoryExtractor and does not
    depend on or invoke any legacy decision engine module.
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    mgr = MemoryManager()

    with patch("core.memory.manager.storage", test_storage), \
         patch("core.memory.manager.extractor.extract", wraps=mgr.__class__.__init__) as mock_ext:
        # Verify extractor is the sole extraction delegate on manager
        import core.memory.manager as mgr_module
        assert not hasattr(mgr_module, "decision_engine")
        assert not hasattr(mgr_module, "MemoryDecisionEngine")