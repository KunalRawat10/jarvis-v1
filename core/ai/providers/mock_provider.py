"""
Mock AI Provider (Testing Fallback)
"""

from core.ai.mock_provider import mock_provider
from core.ai.providers.base import AIProvider


class MockAIProvider(AIProvider):
    name = "mock"

    def is_configured(self) -> bool:
        return True

    def generate(self, prompt: str) -> str:
        return mock_provider.chat(prompt)
