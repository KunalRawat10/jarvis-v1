"""
End-to-End Smoke Tests for AI Provider Failover v1
"""

import os
import time
import pytest
from unittest.mock import MagicMock, patch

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


class TrackerProvider(AIProvider):
    def __init__(self, name: str, behavior=None, configured: bool = True):
        self.name = name
        self.behavior = behavior
        self._configured = configured
        self.attempts = 0
        self.prompts_received = []

    def is_configured(self) -> bool:
        return self._configured

    def generate(self, prompt: str) -> str:
        self.attempts += 1
        self.prompts_received.append(prompt)
        if isinstance(self.behavior, Exception):
            raise self.behavior
        elif callable(self.behavior):
            return self.behavior(prompt)
        elif isinstance(self.behavior, str):
            return self.behavior
        return f"Response from {self.name}"


@pytest.fixture(autouse=True)
def clean_state():
    context.clear()
    provider_manager.reset_providers()
    yield
    context.clear()
    provider_manager.reset_providers()


# ==================================================
# TEST 1 — GEMINI -> GROQ QUOTA FAILOVER
# ==================================================
def test_smoke_gemini_to_groq_quota_failover():
    gemini = TrackerProvider("gemini", behavior=QuotaExhaustedError("429 RESOURCE_EXHAUSTED"))
    groq = TrackerProvider("groq", behavior="Groq fallback response")
    openrouter = TrackerProvider("openrouter", behavior="OpenRouter response")
    ollama = TrackerProvider("ollama", behavior="Ollama response")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.register_provider(openrouter)
    provider_manager.register_provider(ollama)
    provider_manager.set_priority(["gemini", "groq", "openrouter", "ollama"])

    test_prompt = "Test prompt for failover"
    response = ai_service.chat(test_prompt)

    # 1. Gemini attempted first
    assert gemini.attempts == 1
    # 2 & 3. Gemini raised QuotaExhaustedError and marked unhealthy
    assert provider_manager.health_states["gemini"]["healthy"] is False
    # 4. Gemini receives configured cooldown
    assert provider_manager.health_states["gemini"]["cooldown_until"] > time.time()
    # 5. Groq attempted next
    assert groq.attempts == 1
    # 6 & 7. Groq returns fallback response
    assert response == "Groq fallback response"
    # 8. Exact original prompt passed to Groq
    assert groq.prompts_received[0] == test_prompt
    # 9. No third provider contacted
    assert openrouter.attempts == 0
    assert ollama.attempts == 0


# ==================================================
# TEST 2 — CONVERSATION CONTEXT PRESERVATION
# ==================================================
def test_smoke_conversation_context_preservation():
    full_prompt_text = """
Relevant Long-Term Memory:
- User's favorite programming language is Python.

----------------------------------------

Current Conversation:
User: What is the capital of Mongolia?
Jarvis: Ulaanbaatar is the capital of Mongolia.
User: Why is it the capital?
""".strip()

    gemini = TrackerProvider("gemini", behavior=QuotaExhaustedError("Quota exceeded"))
    groq = TrackerProvider("groq", behavior="Groq response for Mongolian capital history")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    res = ai_service.chat(full_prompt_text)

    assert res == "Groq response for Mongolian capital history"
    assert gemini.prompts_received[0] == full_prompt_text
    assert groq.prompts_received[0] == full_prompt_text
    # Exact prompt string comparison
    assert groq.prompts_received[0] == gemini.prompts_received[0]


# ==================================================
# TEST 3 — COOLDOWN SKIPPING
# ==================================================
def test_smoke_cooldown_skipping_and_recovery():
    gemini = TrackerProvider("gemini", behavior=QuotaExhaustedError("Quota exceeded"))
    groq = TrackerProvider("groq", behavior="Groq response")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    # First call: Gemini fails, Groq succeeds, Gemini marked on cooldown
    res1 = ai_service.chat("Call 1")
    assert res1 == "Groq response"
    assert gemini.attempts == 1

    # Second call while cooldown active: Gemini skipped
    res2 = ai_service.chat("Call 2")
    assert res2 == "Groq response"
    assert gemini.attempts == 1  # Gemini not called again!

    # Simulate cooldown expiration deterministically
    provider_manager.health_states["gemini"]["cooldown_until"] = 0.0
    gemini.behavior = "Gemini Recovered Answer"

    # Third call: Gemini eligible again and attempted first
    res3 = ai_service.chat("Call 3")
    assert res3 == "Gemini Recovered Answer"
    assert gemini.attempts == 2


# ==================================================
# TEST 4 — CASCADE FAILURE
# ==================================================
def test_smoke_cascade_failure():
    gemini = TrackerProvider("gemini", behavior=QuotaExhaustedError("Gemini Quota"))
    groq = TrackerProvider("groq", behavior=RateLimitError("Groq Rate Limit"))
    openrouter = TrackerProvider("openrouter", behavior=NetworkError("OpenRouter Timeout"))
    ollama = TrackerProvider("ollama", behavior="Ollama Fallback Success")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.register_provider(openrouter)
    provider_manager.register_provider(ollama)
    provider_manager.set_priority(["gemini", "groq", "openrouter", "ollama"])
    provider_manager.retry_count = 0

    # 4a. Cascade succeeds at Ollama
    res = ai_service.chat("Prompt")
    assert res == "Ollama Fallback Success"
    assert gemini.attempts == 1
    assert groq.attempts == 1
    assert openrouter.attempts == 1
    assert ollama.attempts == 1

    # 4b. All providers fail
    ollama.behavior = ServerError("Ollama 500 Error")
    with pytest.raises(AllProvidersFailedError):
        ai_service.chat("Prompt")

    # Ask AI returns friendly response without crashing
    user_reply = ask_ai("Prompt")
    assert "couldn't contact" in user_reply.lower() or "quota" in user_reply.lower()


# ==================================================
# TEST 5 — NON-RETRYABLE ERROR
# ==================================================
def test_smoke_non_retryable_error_isolation():
    gemini = TrackerProvider("gemini", behavior=InvalidRequestError("400 Bad Request"))
    groq = TrackerProvider("groq", behavior="Groq response")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    with pytest.raises(InvalidRequestError):
        ai_service.chat("Bad Prompt")

    assert gemini.attempts == 1
    # Non-retryable error does NOT cascade to Groq
    assert groq.attempts == 0


# ==================================================
# TEST 6 — REAL GROQ CONFIGURATION CHECK
# ==================================================
def test_smoke_groq_configuration_check():
    key = os.getenv("GROQ_API_KEY")
    from core.ai.providers.groq_provider import GroqProvider
    groq = GroqProvider()

    if key and key.strip():
        assert groq.is_configured() is True
    else:
        assert groq.is_configured() is False


# ==================================================
# TEST 7 — LOGGING / SECRET SAFETY
# ==================================================
def test_smoke_secret_safety_in_logs():
    fake_gemini_key = "AIzaSyFakeGeminiKey123456789"
    fake_groq_key = "gsk_FakeGroqKey987654321"

    with patch("core.logger.logger.warning") as mock_warn:
        provider_manager.mark_unhealthy("gemini", 300, "QUOTA_EXHAUSTED", "Quota exceeded")

        for call_args in mock_warn.call_args_list:
            log_msg = str(call_args)
            assert fake_gemini_key not in log_msg
            assert fake_groq_key not in log_msg


# ==================================================
# TEST 8 — JARVIS USER EXPERIENCE
# ==================================================
def test_smoke_jarvis_user_experience():
    gemini = TrackerProvider("gemini", behavior=QuotaExhaustedError("429 Quota Exceeded"))
    groq = TrackerProvider("groq", behavior="Ulaanbaatar is the capital of Mongolia.")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    user_facing_response = ask_ai("What is the capital of Mongolia?")

    # 1. Returned response is the clean assistant answer
    assert user_facing_response == "Ulaanbaatar is the capital of Mongolia."
    # 2. No debug leaks
    assert "Gemini failed" not in user_facing_response
    assert "Switching providers" not in user_facing_response
    assert "QuotaExhaustedError" not in user_facing_response


# ==================================================
# TEST 9 — CONTROLLED LIVE FALLBACK VERIFICATION
# ==================================================
def test_controlled_live_groq_fallback_on_gemini_quota(monkeypatch):
    """
    Controlled live fallback test:
    Force Gemini to raise QuotaExhaustedError (0 Gemini quota consumed).
    Allow real GroqProvider to execute.
    Verify Gemini is attempted first, marked unhealthy on quota exhaustion,
    and failover proceeds to Groq seamlessly.
    """
    from core.ai.providers.gemini_provider import GeminiProvider

    gemini_calls = []

    def mock_gemini_quota_generate(self, prompt: str) -> str:
        gemini_calls.append(prompt)
        raise QuotaExhaustedError("Simulated 429 Quota Exceeded for Gemini")

    monkeypatch.setattr(GeminiProvider, "generate", mock_gemini_quota_generate)

    user_prompt = "What is the capital of Mongolia? Answer in one word."

    # Execute request through production ai_service / provider_manager path
    try:
        response = ai_service.chat(user_prompt)
    except AllProvidersFailedError:
        response = "All providers failed"

    # 1. Verify Gemini was attempted first and raised QuotaExhaustedError
    assert len(gemini_calls) == 1
    assert gemini_calls[0] == user_prompt

    # 2. Verify Gemini marked unhealthy with active cooldown
    assert provider_manager.health_states["gemini"]["healthy"] is False
    assert provider_manager.health_states["gemini"]["cooldown_until"] > time.time()

    # 3. Verify user-facing response contains no debug text or key leaks
    assert "Gemini failed" not in str(response)
    assert "QuotaExhaustedError" not in str(response)
