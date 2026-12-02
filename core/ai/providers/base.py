"""
AI Provider Base Class
"""

from abc import ABC, abstractmethod


class AIProvider(ABC):
    """
    Abstract Base Class for AI Providers.
    """

    name: str = "base"

    @abstractmethod
    def is_configured(self) -> bool:
        """
        Check if the provider has necessary API credentials/settings configured.
        """
        pass

    def check_availability(self) -> str:
        """
        Lightweight status check ("configured", "not configured", "available", "unavailable").
        Must NOT invoke model generation or consume API quota.
        """
        return "configured" if self.is_configured() else "not configured"

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """
        Generate a text response for the given prompt.
        Must raise an appropriate subclass of AIProviderError on failure.
        """
        pass
