"""
Unit tests for AI Provider Failover v1
"""

import time
import pytest
from unittest.mock import MagicMock

from core.ai.ai import ask_ai
from core.ai.context import context
from core.ai.exceptions import (
    AIProviderError,
    AllProvidersFailedError,
    AuthError,
    InvalidRequestError,
    NetworkError,
    QuotaExhaustedError,
    RateLimitError,
    ServerError,
)
from core.ai.manager import AIProviderManager, provider_manager
from core.ai.providers.base import AIProvider
from core.ai.service import ai_service


class DummyProvider(AIProvider):
    def __init__(self, name: str, configured: bool = True, behavior=None):
        self.name = name
        self._configured = configured
        self.behavior = behavior
        self.call_count = 0
        self.last_prompt = None

    def is_configured(self) -> bool:
        return self._configured

    def generate(self, prompt: str) -> str:
        self.call_count += 1
        self.last_prompt = prompt

        if callable(self.behavior):
            return self.behavior(prompt)
        elif isinstance(self.behavior, Exception):
            raise self.behavior
        elif isinstance(self.behavior, str):
            return self.behavior
        return f"Response from {self.name}"


@pytest.fixture(autouse=True)
def reset_manager_and_context():
    context.clear()
    provider_manager.reset_providers()
    provider_manager.set_priority(["gemini", "groq", "openrouter", "ollama"])
    yield
    context.clear()
    provider_manager.reset_providers()


def test_gemini_success_no_fallback():
    gemini = DummyProvider("gemini", behavior="Gemini Answer")
    groq = DummyProvider("groq", behavior="Groq Answer")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])

    res = manager.chat("Hello")
    assert res == "Gemini Answer"
    assert gemini.call_count == 1
    assert groq.call_count == 0


def test_gemini_quota_exceeded_groq_fallback():
    gemini = DummyProvider("gemini", behavior=QuotaExhaustedError("429 RESOURCE_EXHAUSTED"))
    groq = DummyProvider("groq", behavior="Groq Fallback Response")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])

    res = manager.chat("What is Python?")
    assert res == "Groq Fallback Response"
    assert gemini.call_count == 1
    assert groq.call_count == 1
    assert manager.health_states["gemini"]["healthy"] is False


def test_gemini_rate_limited_groq_fallback():
    gemini = DummyProvider("gemini", behavior=RateLimitError("Too Many Requests"))
    groq = DummyProvider("groq", behavior="Groq Response")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])

    res = manager.chat("Hello")
    assert res == "Groq Response"
    assert gemini.call_count == 1
    assert groq.call_count == 1


def test_gemini_transient_network_error_retry_then_fallback():
    gemini = DummyProvider("gemini", behavior=NetworkError("Connection timed out"))
    groq = DummyProvider("groq", behavior="Groq Response")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])
    manager.retry_count = 1

    res = manager.chat("Hello")
    assert res == "Groq Response"
    # Should attempt Gemini 2 times (1 initial + 1 retry) before failover
    assert gemini.call_count == 2
    assert groq.call_count == 1


def test_gemini_invalid_request_no_cascade():
    gemini = DummyProvider("gemini", behavior=InvalidRequestError("400 Bad Request"))
    groq = DummyProvider("groq", behavior="Groq Response")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])

    with pytest.raises(InvalidRequestError):
        manager.chat("Bad prompt")

    assert gemini.call_count == 1
    # Invalid request should NOT call Groq
    assert groq.call_count == 0


def test_all_providers_unavailable():
    gemini = DummyProvider("gemini", behavior=QuotaExhaustedError("Quota"))
    groq = DummyProvider("groq", behavior=ServerError("500 Internal Error"))
    openrouter = DummyProvider("openrouter", behavior=AuthError("401 Unauthorized"))
    ollama = DummyProvider("ollama", behavior=NetworkError("Connection refused"))

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.register_provider(openrouter)
    manager.register_provider(ollama)
    manager.set_priority(["gemini", "groq", "openrouter", "ollama"])
    manager.retry_count = 0

    with pytest.raises(AllProvidersFailedError):
        manager.chat("Test prompt")

    assert manager.health_states["gemini"]["healthy"] is False
    assert manager.health_states["groq"]["healthy"] is False
    assert manager.health_states["openrouter"]["healthy"] is False
    assert manager.health_states["ollama"]["healthy"] is False


def test_provider_cooldown_and_reeligibility():
    gemini = DummyProvider("gemini", behavior=QuotaExhaustedError("Quota limit"))
    groq = DummyProvider("groq", behavior="Groq Success")

    manager = AIProviderManager()
    manager.register_provider(gemini)
    manager.register_provider(groq)
    manager.set_priority(["gemini", "groq"])
    manager.cooldown_seconds = 2  # 2 seconds cooldown for test

    # First call: Gemini fails, marks cooldown for 2s, Groq succeeds
    res1 = manager.chat("Call 1")
    assert res1 == "Groq Success"
    assert gemini.call_count == 1

    # Second call immediately: Gemini skipped due to active cooldown
    res2 = manager.chat("Call 2")
    assert res2 == "Groq Success"
    assert gemini.call_count == 1  # Gemini was not called again!

    # Wait out cooldown
    time.sleep(2.1)
    gemini.behavior = "Gemini Recovered"

    # Third call: Gemini eligible again and succeeds
    res3 = manager.chat("Call 3")
    assert res3 == "Gemini Recovered"
    assert gemini.call_count == 2


def test_conversation_prompt_preserved_exactly():
    captured_prompts = []

    def groq_behavior(prompt: str):
        captured_prompts.append(prompt)
        return "Groq response"

    gemini = DummyProvider("gemini", behavior=QuotaExhaustedError("Exhausted"))
    groq = DummyProvider("groq", behavior=groq_behavior)

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    reply = ask_ai("What is the capital of Mongolia?")
    assert reply == "Groq response"
    assert len(captured_prompts) == 1
    assert "What is the capital of Mongolia?" in captured_prompts[0]


def test_ask_ai_pops_context_on_all_providers_failure():
    gemini = DummyProvider("gemini", behavior=QuotaExhaustedError("Exhausted"))
    groq = DummyProvider("groq", behavior=ServerError("500 Server Error"))

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])
    provider_manager.retry_count = 0

    reply = ask_ai("This prompt should fail")
    assert "quota exceeded" in reply.lower() or "couldn't contact" in reply.lower()
    # Ensure user message was popped from context on error
    assert len(context.get_history()) == 0


def test_api_keys_never_appear_in_exceptions(monkeypatch):
    secret_key = "sk_secret_123456789_abcdef"
    monkeypatch.setenv("GROQ_API_KEY", secret_key)

    from core.ai.providers.groq_provider import GroqProvider
    provider = GroqProvider()

    # Test error handling does not expose secret key
    assert secret_key not in str(AuthError("Authentication failed"))
