import pytest
from core.notes.manager import notes_manager

def test_notes_manager():
    res_create = notes_manager.create_note("ShoppingTest")
    assert "created" in res_create.lower() or "already exists" in res_create.lower()
    
    notes_manager.delete_note("ShoppingTest")