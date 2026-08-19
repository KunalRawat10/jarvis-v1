"""
Unit tests for Provider Health & Automatic Recovery v1
"""

import time
import pytest

from core.ai.context import context
from core.ai.exceptions import QuotaExhaustedError
from core.ai.manager import AIProviderManager, provider_manager
from core.ai.providers.base import AIProvider
from core.ai.service import ai_service


class DummyTestProvider(AIProvider):
    def __init__(self, name: str, behavior=None, configured: bool = True):
        self.name = name
        self.behavior = behavior
        self._configured = configured
        self.attempts = 0
        self.prompts = []

    def is_configured(self) -> bool:
        return self._configured

    def generate(self, prompt: str) -> str:
        self.attempts += 1
        self.prompts.append(prompt)
        if isinstance(self.behavior, Exception):
            raise self.behavior
        elif callable(self.behavior):
            return self.behavior(prompt)
        elif isinstance(self.behavior, str):
            return self.behavior
        return f"Response from {self.name}"


@pytest.fixture(autouse=True)
def clean_manager_state():
    context.clear()
    provider_manager.reset_providers()
    yield
    context.clear()
    provider_manager.reset_providers()


# ==================================================
# 1. COOLDOWN EXPIRATION ELIGIBILITY
# ==================================================
def test_cooldown_expiration_eligibility():
    manager = AIProviderManager()
    p = DummyTestProvider("gemini")
    manager.register_provider(p)

    # Mark unhealthy with 300s cooldown
    manager.mark_unhealthy("gemini", 300.0, "QUOTA_EXHAUSTED", "Quota exceeded")
    assert manager.health_states["gemini"]["healthy"] is False
    assert manager.is_provider_eligible("gemini") is False

    # Simulate cooldown expiration deterministically
    manager.health_states["gemini"]["cooldown_until"] = time.time() - 1.0

    # Eligibility check should automatically restore healthy status
    assert manager.is_provider_eligible("gemini") is True
    assert manager.health_states["gemini"]["healthy"] is True


# ==================================================
# 2. SUCCESSFUL GEMINI RECOVERY
# ==================================================
def test_successful_gemini_recovery():
    gemini = DummyTestProvider("gemini", behavior=QuotaExhaustedError("Quota exceeded"))
    groq = DummyTestProvider("groq", behavior="Groq Fallback Answer")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    # 1st Request: Gemini fails, Groq handles request, Gemini marked unhealthy
    res1 = ai_service.chat("Request 1")
    assert res1 == "Groq Fallback Answer"
    assert gemini.attempts == 1
    assert groq.attempts == 1
    assert provider_manager.health_states["gemini"]["healthy"] is False

    # 2nd Request while in cooldown: Gemini skipped cleanly
    res2 = ai_service.chat("Request 2")
    assert res2 == "Groq Fallback Answer"
    assert gemini.attempts == 1  # Gemini not called
    assert groq.attempts == 2

    # Deterministically expire Gemini cooldown and recover behavior
    provider_manager.health_states["gemini"]["cooldown_until"] = time.time() - 1.0
    gemini.behavior = "Gemini Recovered Answer"

    # 3rd Request: Gemini becomes eligible again, attempted first, and succeeds!
    res3 = ai_service.chat("Request 3")
    assert res3 == "Gemini Recovered Answer"
    assert gemini.attempts == 2
    assert groq.attempts == 2  # Groq not called!

    # Verify Gemini health state fully restored
    state = provider_manager.health_states["gemini"]
    assert state["healthy"] is True
    assert state["cooldown_until"] == 0.0
    assert state["consecutive_failures"] == 0
    assert state["last_error"] is None

    # 4th Request: Gemini continues to serve as primary
    res4 = ai_service.chat("Request 4")
    assert res4 == "Gemini Recovered Answer"
    assert gemini.attempts == 3


# ==================================================
# 3. FAILED GEMINI RECOVERY FOLLOWED BY FALLBACK
# ==================================================
def test_failed_gemini_recovery_followed_by_fallback():
    gemini = DummyTestProvider("gemini", behavior=QuotaExhaustedError("Quota exceeded"))
    groq = DummyTestProvider("groq", behavior="Groq Secondary Answer")

    provider_manager.register_provider(gemini)
    provider_manager.register_provider(groq)
    provider_manager.set_priority(["gemini", "groq"])

    # Initial failure -> Groq handles
    res1 = ai_service.chat("Request 1")
    assert res1 == "Groq Secondary Answer"
    assert gemini.attempts == 1

    # Cooldown expires, but Gemini API is STILL quota exhausted
    provider_manager.health_states["gemini"]["cooldown_until"] = time.time() - 1.0
    gemini.behavior = QuotaExhaustedError("Quota still exceeded")

    # Recovery attempt: Gemini tried first, fails again, gets new cooldown, Groq handles
    res2 = ai_service.chat("Request 2")
    assert res2 == "Groq Secondary Answer"
    assert gemini.attempts == 2
    assert groq.attempts == 2

    # Verify Gemini gets new cooldown and consecutive failures incremented
    state = provider_manager.health_states["gemini"]
    assert state["healthy"] is False
    assert state["cooldown_until"] > time.time()
    assert state["consecutive_failures"] == 2


# ==================================================
# 4. PROVIDER STATE ISOLATION & RESET
# ==================================================
def test_provider_state_isolation_and_reset():
    manager = AIProviderManager()
    manager.mark_unhealthy("gemini", 300.0, "QUOTA_EXHAUSTED", "Quota exceeded")
    manager.mark_unhealthy("groq", 600.0, "AUTH_ERROR", "Invalid key")

    assert manager.health_states["gemini"]["healthy"] is False
    assert manager.health_states["groq"]["healthy"] is False

    # Test reset_health_states
    manager.reset_health_states()

    for name in ["gemini", "groq", "openrouter", "ollama", "mock"]:
        state = manager.health_states[name]
        assert state["healthy"] is True
        assert state["cooldown_until"] == 0.0
        assert state["consecutive_failures"] == 0
        assert state["last_error"] is None

    # Test reset_providers
    manager.register_provider(DummyTestProvider("custom_provider"))
    assert "custom_provider" in manager.providers

    manager.reset_providers()
    assert "custom_provider" not in manager.providers
    assert list(manager.providers.keys()) == ["gemini", "groq", "openrouter", "ollama", "mock"]
