import pytest
from core.memory.manager import memory_manager

def test_memory_pipeline_process():
    memory_manager.process_conversation("My name is Kunal.", "Nice to meet you!")
    all_mem = memory_manager.get_all_memory()
    assert isinstance(all_mem, str)