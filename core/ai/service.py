"""
AI Service

Single interface for every AI request made by Jarvis.

Supported providers:
- Gemini
- Mock

Future providers:
- OpenAI
- Claude
- Ollama
"""

from google import genai

from config.settings import (
    AI_PROVIDER,
    API_KEY,
    MODEL_NAME,
)

from core.ai.mock_provider import mock_provider
from core.logger import logger


class AIService:

    def __init__(self):

        self.provider = AI_PROVIDER.lower()

        self.client = None

        if self.provider == "gemini":

            self.client = genai.Client(
                api_key=API_KEY
            )

        logger.info(
            f"AI Provider: {self.provider}"
        )

    def set_provider(self, provider: str):
        """
        Switch providers at runtime.
        """

        provider = provider.lower()

        if provider not in [
            "gemini",
            "mock",
        ]:
            raise ValueError(
                f"Unknown provider: {provider}"
            )

        self.provider = provider

        if provider == "gemini":

            self.client = genai.Client(
                api_key=API_KEY
            )

        logger.info(
            f"Switched AI provider to: {provider}"
        )

    def chat(self, prompt: str) -> str:
        """
        Generate a response using the
        configured provider.
        """

        if self.provider == "mock":

            logger.info(
                "Using Mock Provider."
            )

            return mock_provider.chat(prompt)

        logger.info(
            "Using Gemini Provider."
        )

        response = self.client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        if not response.text:

            raise RuntimeError(
                "Empty response from Gemini."
            )

        return response.text.strip()


ai_service = AIService()