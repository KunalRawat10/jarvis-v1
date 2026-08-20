import pytest
from unittest.mock import patch

from core.ai.ai import ask_ai, is_explicitly_detailed_request


def test_is_explicitly_detailed_request_detection():
    assert is_explicitly_detailed_request("Explain quantum computing in detail") is True
    assert is_explicitly_detailed_request("Give me a detailed breakdown") is True
    assert is_explicitly_detailed_request("Write code for quicksort") is True
    assert is_explicitly_detailed_request("What is quantum computing?") is False
    assert is_explicitly_detailed_request("Tell me about Python") is False


def test_concise_directive_included_for_general_questions():
    with patch("core.ai.service.ai_service.chat", return_value="Quantum computing uses qubits.") as mock_chat:
        resp = ask_ai("What is quantum computing?")
        assert resp == "Quantum computing uses qubits."
        mock_chat.assert_called_once()
        sent_prompt = mock_chat.call_args[0][0]
        assert "[SYSTEM VOICE DIRECTIVE]" in sent_prompt
        assert "maximum 35 words" in sent_prompt


def test_concise_directive_omitted_for_explicit_detailed_requests():
    with patch("core.ai.service.ai_service.chat", return_value="Here is a detailed explanation...") as mock_chat:
        resp = ask_ai("Explain quantum computing in detail.")
        assert resp == "Here is a detailed explanation..."
        mock_chat.assert_called_once()
        sent_prompt = mock_chat.call_args[0][0]
        assert "[SYSTEM VOICE DIRECTIVE]" not in sent_prompt
