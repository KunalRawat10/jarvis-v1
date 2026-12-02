"""
AI Provider Manager

Manages provider priorities, health states, error classification,
cooldown periods, retries, and automatic failover.
"""

import time
from typing import Dict, List, Optional

from config.settings import (
    AI_FAILOVER_ENABLED,
    AI_PROVIDER_COOLDOWN_SECONDS,
    AI_PROVIDER_PRIORITY,
    AI_PROVIDER_RETRY_COUNT,
)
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
from core.ai.providers.base import AIProvider
from core.ai.providers.gemini_provider import GeminiProvider
from core.ai.providers.groq_provider import GroqProvider
from core.ai.providers.mock_provider import MockAIProvider
from core.ai.providers.ollama_provider import OllamaProvider
from core.ai.providers.openrouter_provider import OpenRouterProvider
from core.logger import logger


class AIProviderManager:
    def __init__(self):
        self.providers: Dict[str, AIProvider] = {
            "gemini": GeminiProvider(),
            "groq": GroqProvider(),
            "openrouter": OpenRouterProvider(),
            "ollama": OllamaProvider(),
            "mock": MockAIProvider(),
        }

        self.priority: List[str] = [p.strip().lower() for p in AI_PROVIDER_PRIORITY if p.strip()]
        self.failover_enabled: bool = AI_FAILOVER_ENABLED
        self.cooldown_seconds: int = AI_PROVIDER_COOLDOWN_SECONDS
        self.retry_count: int = AI_PROVIDER_RETRY_COUNT

        self.health_states: Dict[str, dict] = {}
        self._init_health_states()

    def _init_health_states(self):
        for name in self.providers.keys():
            self.health_states[name] = {
                "name": name,
                "enabled": True,
                "healthy": True,
                "cooldown_until": 0.0,
                "consecutive_failures": 0,
                "last_error": None,
                "last_error_type": None,
            }

    def register_provider(self, provider: AIProvider):
        """Register or replace a provider instance."""
        name = provider.name.lower()
        self.providers[name] = provider
        if name not in self.health_states:
            self.health_states[name] = {
                "name": name,
                "enabled": True,
                "healthy": True,
                "cooldown_until": 0.0,
                "consecutive_failures": 0,
                "last_error": None,
                "last_error_type": None,
            }

    def set_priority(self, priority: List[str]):
        """Override provider priority order."""
        self.priority = [p.strip().lower() for p in priority if p.strip()]

    def set_provider(self, provider_name: str):
        """
        Set a single active provider for testing or direct mode.
        Places provider_name as the top priority.
        """
        name = provider_name.strip().lower()
        if name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")

        # Ensure chosen provider is prioritized
        new_priority = [name] + [p for p in self.priority if p != name]
        self.priority = new_priority

        # Re-initialize client on provider if supported (e.g. GeminiProvider)
        provider = self.providers[name]
        if hasattr(provider, "_init_client"):
            provider._init_client()

        # Reset health state for this provider so manual switch succeeds
        self.health_states[name]["healthy"] = True
        self.health_states[name]["cooldown_until"] = 0.0
        self.health_states[name]["consecutive_failures"] = 0

    def reset_health_states(self):
        """Reset all provider health states to healthy."""
        self._init_health_states()

    def reset_providers(self):
        """Reset registered providers back to default instances and priority."""
        self.providers = {
            "gemini": GeminiProvider(),
            "groq": GroqProvider(),
            "openrouter": OpenRouterProvider(),
            "ollama": OllamaProvider(),
            "mock": MockAIProvider(),
        }
        self.priority = [p.strip().lower() for p in AI_PROVIDER_PRIORITY if p.strip()]
        self.failover_enabled = AI_FAILOVER_ENABLED
        self.cooldown_seconds = AI_PROVIDER_COOLDOWN_SECONDS
        self.retry_count = AI_PROVIDER_RETRY_COUNT
        self._init_health_states()

    def get_configuration_status(self) -> Dict[str, str]:
        """
        Inspect configuration and availability for all registered providers.
        Returns status mapping without secret information or network model calls.
        """
        statuses = {}
        for name, provider in self.providers.items():
            statuses[name] = provider.check_availability()
        return statuses

    def run_startup_diagnostics(self) -> Dict[str, str]:
        """
        Perform lightweight safe startup diagnostics and log provider readiness.
        Does NOT invoke model generation or consume API quota.
        """
        statuses = self.get_configuration_status()
        logger.info("AI Provider Readiness Diagnostics:")
        for name in self.priority:
            status = statuses.get(name, "unknown")
            role = "Primary" if name == self.priority[0] else "Fallback"
            logger.info(f"  - [{role}] {name}: {status}")
        return statuses

    def is_provider_eligible(self, name: str) -> bool:
        """Check if provider is configured, enabled, and not in cooldown."""
        provider = self.providers.get(name)
        if not provider or not provider.is_configured():
            return False

        state = self.health_states.get(name)
        if not state or not state["enabled"]:
            return False

        now = time.time()
        if state["cooldown_until"] > now:
            logger.debug(
                f"Provider {name} skipped: in cooldown until {state['cooldown_until'] - now:.1f}s"
            )
            return False

        # Cooldown expired, mark healthy again
        if not state["healthy"] and now >= state["cooldown_until"]:
            state["healthy"] = True
            logger.info(f"Provider {name} cooldown expired. Marked back as healthy.")

        return True

    def mark_unhealthy(self, name: str, cooldown_seconds: float, error_type: str, error_msg: str):
        """Mark provider unhealthy with cooldown timestamp."""
        state = self.health_states.get(name)
        if state:
            state["healthy"] = False
            state["cooldown_until"] = time.time() + cooldown_seconds
            state["consecutive_failures"] += 1
            state["last_error"] = error_msg
            state["last_error_type"] = error_type
            logger.warning(
                f"Provider '{name}' marked unhealthy ({error_type}). Cooldown: {cooldown_seconds}s."
            )

    def mark_healthy(self, name: str):
        """Mark provider healthy on successful request."""
        state = self.health_states.get(name)
        if state:
            state["healthy"] = True
            state["cooldown_until"] = 0.0
            state["consecutive_failures"] = 0
            state["last_error"] = None
            state["last_error_type"] = None

    def chat(self, prompt: str) -> str:
        """
        Generate a response using the priority list and automatic failover.
        Preserves exact prompt string.
        """
        attempted_providers = []
        last_exception: Optional[Exception] = None

        providers_to_try = self.priority
        if not self.failover_enabled and len(providers_to_try) > 0:
            providers_to_try = [providers_to_try[0]]

        for provider_name in providers_to_try:
            if not self.is_provider_eligible(provider_name):
                continue

            provider = self.providers[provider_name]
            attempted_providers.append(provider_name)
            logger.info(f"Attempting AI request with provider: '{provider_name}'")

            # Retry loop for transient network/server errors
            max_attempts = 1 + (self.retry_count if self.failover_enabled else 0)
            for attempt in range(1, max_attempts + 1):
                try:
                    response_text = provider.generate(prompt)
                    self.mark_healthy(provider_name)
                    logger.info(f"Successfully generated response from AI provider: '{provider_name}'")
                    return response_text

                except InvalidRequestError as e:
                    # Invalid requests must NOT cascade across providers
                    logger.error(f"Invalid request on provider '{provider_name}': {e}")
                    raise

                except (QuotaExhaustedError, RateLimitError) as e:
                    last_exception = e
                    cooldown = self.cooldown_seconds
                    self.mark_unhealthy(provider_name, cooldown, "QUOTA_EXHAUSTED", str(e))
                    logger.warning(f"Provider '{provider_name}' quota/rate limit error. Triggering immediate failover.")
                    break  # Break retry loop, proceed to next provider

                except AuthError as e:
                    last_exception = e
                    self.mark_unhealthy(provider_name, 1800.0, "AUTH_ERROR", str(e))
                    logger.warning(f"Provider '{provider_name}' authentication failed. Triggering immediate failover.")
                    break  # Break retry loop, proceed to next provider

                except (NetworkError, ServerError) as e:
                    last_exception = e
                    if attempt < max_attempts:
                        logger.warning(
                            f"Transient error on '{provider_name}' (attempt {attempt}/{max_attempts}): {e}. Retrying..."
                        )
                        time.sleep(0.5)
                        continue
                    else:
                        self.mark_unhealthy(provider_name, 30.0, "TRANSIENT_ERROR", str(e))
                        logger.warning(
                            f"Provider '{provider_name}' failed after {max_attempts} attempts. Triggering failover."
                        )
                        break

                except Exception as e:
                    last_exception = e
                    self.mark_unhealthy(provider_name, 60.0, "UNKNOWN_ERROR", str(e))
                    logger.warning(f"Unexpected error on provider '{provider_name}': {e}. Triggering failover.")
                    break

        # If loop finishes without returning a response
        if not attempted_providers:
            raise AllProvidersFailedError(
                "No eligible AI providers available (all are unconfigured or in active cooldown)."
            )

        raise AllProvidersFailedError(
            f"All attempted AI providers failed ({', '.join(attempted_providers)}). Last error: {last_exception}"
        )


provider_manager = AIProviderManager()
