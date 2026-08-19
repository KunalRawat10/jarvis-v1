"""
Unit tests for Provider Configuration & Safe Startup Diagnostics v1
"""

import os
import pytest
from unittest.mock import MagicMock, patch

from core.ai.manager import AIProviderManager, provider_manager
from core.ai.providers.gemini_provider import GeminiProvider
from core.ai.providers.groq_provider import GroqProvider
from core.ai.providers.ollama_provider import OllamaProvider
from core.ai.providers.openrouter_provider import OpenRouterProvider


@pytest.fixture(autouse=True)
def reset_state():
    provider_manager.reset_providers()
    yield
    provider_manager.reset_providers()


def test_get_configuration_status_detection(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test_gemini_key")
    monkeypatch.setenv("GROQ_API_KEY", "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    manager = AIProviderManager()
    statuses = manager.get_configuration_status()

    assert statuses["gemini"] == "configured"
    assert statuses["groq"] == "not configured"
    assert statuses["openrouter"] == "not configured"
    assert statuses["mock"] == "configured"
    assert statuses["ollama"] in ("available", "unavailable")


def test_startup_diagnostics_logging(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test_key_123")
    monkeypatch.setenv("GROQ_API_KEY", "")

    with patch("core.logger.logger.info") as mock_info:
        manager = AIProviderManager()
        manager.run_startup_diagnostics()

        logged_strings = [str(call_args) for call_args in mock_info.call_args_list]

        # Verify summary was logged
        assert any("AI Provider Readiness Diagnostics:" in s for s in logged_strings)
        assert any("gemini: configured" in s for s in logged_strings)
        assert any("groq: not configured" in s for s in logged_strings)

        # Verify secret safety (no key value in logs)
        for log_str in logged_strings:
            assert "test_key_123" not in log_str


def test_unconfigured_providers_skipped_silently(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GROQ_API_KEY", "")

    groq = GroqProvider()
    assert groq.is_configured() is False

    manager = AIProviderManager()
    assert manager.is_provider_eligible("groq") is False


def test_missing_optional_keys_no_crash(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    # Initializing manager or provider must not raise exceptions
    manager = AIProviderManager()
    statuses = manager.get_configuration_status()
    assert statuses["groq"] == "not configured"
    assert statuses["openrouter"] == "not configured"


def test_ollama_non_generating_availability_check():
    ollama = OllamaProvider()

    # Mock successful ping to /api/tags
    with patch("requests.get") as mock_get:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        status = ollama.check_availability()
        assert status == "available"

        # Verify endpoint called was /api/tags, NOT /api/generate
        mock_get.assert_called_once()
        call_url = mock_get.call_args[0][0]
        assert "/api/tags" in call_url
        assert "/api/generate" not in call_url


def test_no_live_api_or_model_generation_in_diagnostics(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test_key")

    with patch.object(GeminiProvider, "generate") as mock_gemini_gen, \
         patch.object(GroqProvider, "generate") as mock_groq_gen, \
         patch.object(OpenRouterProvider, "generate") as mock_openrouter_gen, \
         patch.object(OllamaProvider, "generate") as mock_ollama_gen:

        manager = AIProviderManager()
        manager.run_startup_diagnostics()

        # Zero calls to model generation
        mock_gemini_gen.assert_not_called()
        mock_groq_gen.assert_not_called()
        mock_openrouter_gen.assert_not_called()
        mock_ollama_gen.assert_not_called()


def test_openrouter_max_tokens_payload_configuration(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test_openrouter_key")
    openrouter = OpenRouterProvider()

    with patch("requests.post") as mock_post:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "choices": [{"message": {"content": "Test OpenRouter response"}}]
        }
        mock_post.return_value = mock_resp

        res = openrouter.generate("Hello OpenRouter")

        assert res == "Test OpenRouter response"
        mock_post.assert_called_once()
        kwargs = mock_post.call_args[1]
        payload = kwargs.get("json", {})
        assert payload.get("max_tokens") == 8192
        assert payload.get("model") == "google/gemini-2.5-flash"
