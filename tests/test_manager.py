import pytest
from core.memory.manager import memory_manager

def test_memory_manager_all_memory():
    all_mem = memory_manager.get_all_memory()
    assert isinstance(all_mem, str)