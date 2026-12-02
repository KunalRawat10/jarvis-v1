"""
AI Service

Single interface for every AI request made by Jarvis.
Delegates provider management, health checks, and failover to AIProviderManager.
"""

import os
from config.settings import AI_PROVIDER
from core.ai.manager import provider_manager
from core.logger import logger


class AIService:

    def __init__(self):
        self.provider = AI_PROVIDER.lower()
        self.set_provider(self.provider)
        provider_manager.run_startup_diagnostics()

    @property
    def client(self):
        """Expose underlying client for backwards compatibility with tests."""
        if self.provider != "gemini":
            return None
        gemini_provider = provider_manager.providers.get("gemini")
        if gemini_provider:
            current_client = getattr(gemini_provider, "client", None)
            if current_client is None and os.getenv("GEMINI_API_KEY") and hasattr(gemini_provider, "_init_client"):
                gemini_provider._init_client()
                current_client = getattr(gemini_provider, "client", None)
            return current_client
        return None

    def set_provider(self, provider: str):
        """
        Switch primary provider at runtime or prioritize specific provider.
        """
        provider = provider.lower()

        allowed_providers = list(provider_manager.providers.keys())

        if provider not in allowed_providers:
            raise ValueError(f"Unknown provider: {provider}")

        # Check API key requirement for gemini to maintain backwards compatibility with existing tests
        if provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key or not api_key.strip():
                raise ValueError(
                    "GEMINI_API_KEY environment variable is missing. Please set GEMINI_API_KEY in your .env file or environment."
                )

        provider_manager.set_provider(provider)
        self.provider = provider

        logger.info(f"Switched primary AI provider to: {provider}")

    def chat(self, prompt: str) -> str:
        """
        Generate a response using the provider manager (with automatic failover).
        """
        return provider_manager.chat(prompt)


ai_service = AIService()