import pytest
from unittest.mock import patch
from core.memory.manager import MemoryManager, memory_manager
from core.memory.storage import MemoryStorage


def test_memory_pipeline_process(tmp_path):
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()
    mgr = MemoryManager()
    with patch("core.memory.manager.storage", test_storage):
        mgr.process_conversation("My name is Kunal.", "Nice to meet you!")
        all_mem = mgr.get_all_memory()
        assert isinstance(all_mem, str)