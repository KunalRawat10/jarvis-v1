import pytest
from core.memory.storage import MemoryStorage


def test_memory_storage_save_and_read(tmp_path):
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    test_storage.save_memory("profile", "user_test", "name", "Kunal")
    assert test_storage.read("profile", "user_test") != ""

    json_file = tmp_path / "profile" / "user_test.json"
    md_file = tmp_path / "profile" / "user_test.md"
    assert json_file.exists()
    assert md_file.exists()