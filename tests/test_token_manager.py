import pytest
from core.ai.token_manager import TokenManager

def test_token_manager():
    tm = TokenManager(max_chars=50)
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi!"},
        {"role": "user", "content": "Tell me everything about Artificial Intelligence."},
    ]
    trimmed = tm.trim(messages)
    assert isinstance(trimmed, list)