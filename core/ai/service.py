"""
AI Service

Single interface for every AI request made by Jarvis.

Current provider:
- Gemini

Future providers:
- OpenAI
- Claude
- Ollama
- Local models
"""

from google import genai

from config.settings import (
    API_KEY,
    MODEL_NAME,
)

from core.logger import logger


class AIService:

    def __init__(self):

        self.client = genai.Client(
            api_key=API_KEY
        )

    def chat(self, prompt: str) -> str:
        """
        Generate a chat response.
        """

        logger.info("Sending request to AI provider...")

        response = self.client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        if not response.text:

            raise RuntimeError(
                "Empty response from AI provider."
            )

        logger.info("AI response received.")

        return response.text.strip()


ai_service = AIService()