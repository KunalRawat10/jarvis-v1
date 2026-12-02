import pytest
from core.memory.storage import storage

def test_memory_storage_save_and_read():
    storage.save_memory("profile", "user_test", "name", "Kunal")
    assert storage.read("profile", "user_test") != ""