import pytest
from core.transcriber import HOTWORDS, INITIAL_PROMPT


def test_hotwords_contains_required_os_and_app_vocabulary():
    required_terms = ["chrome", "notepad", "calculator", "calc", "file"]
    hotwords_lower = HOTWORDS.lower()
    for term in required_terms:
        assert term in hotwords_lower, f"Required term '{term}' missing from HOTWORDS"


def test_initial_prompt_contains_jarvis_identity():
    assert "Jarvis" in INITIAL_PROMPT
