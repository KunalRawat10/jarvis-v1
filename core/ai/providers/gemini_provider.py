"""
Gemini AI Provider
"""

import os
from core.ai.exceptions import (
    AIProviderError,
    AuthError,
    InvalidRequestError,
    NetworkError,
    QuotaExhaustedError,
    RateLimitError,
    ServerError,
)
from core.ai.providers.base import AIProvider
from core.logger import logger


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(self):
        self.client = None
        self._init_client()

    def _init_client(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or not api_key.strip():
            self.client = None
            return

        try:
            from google import genai
            self.client = genai.Client(api_key=api_key)
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini client: {e}")
            self.client = None

    def is_configured(self) -> bool:
        api_key = os.getenv("GEMINI_API_KEY")
        return bool(api_key and api_key.strip())

    def generate(self, prompt: str) -> str:
        if not self.is_configured():
            raise AuthError("GEMINI_API_KEY environment variable is missing or empty.")

        # Re-init client if it was not created yet or if env/monkeypatch changed
        if self.client is None or os.getenv("GEMINI_API_KEY"):
            self._init_client()

        if self.client is None:
            raise AuthError("Gemini client initialization failed.")

        try:
            from config.settings import GEMINI_MODEL_NAME
            model_name = GEMINI_MODEL_NAME
        except ImportError:
            model_name = "gemini-3.6-flash"

        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt,
            )

            if not response or not getattr(response, "text", None):
                raise ServerError("Empty response received from Gemini.")

            return response.text.strip()

        except Exception as e:
            err_msg = str(e).lower()

            if "429" in err_msg or "resource_exhausted" in err_msg or "quota" in err_msg:
                raise QuotaExhaustedError(f"Gemini quota exhausted: {e}") from e
            elif "rate_limit" in err_msg:
                raise RateLimitError(f"Gemini rate limited: {e}") from e
            elif "401" in err_msg or "403" in err_msg or "api_key_invalid" in err_msg or "invalid api key" in err_msg:
                raise AuthError(f"Gemini authentication failed: {e}") from e
            elif "400" in err_msg or "invalid_argument" in err_msg or "bad request" in err_msg:
                raise InvalidRequestError(f"Gemini invalid request: {e}") from e
            elif "500" in err_msg or "502" in err_msg or "503" in err_msg or "504" in err_msg or "internal error" in err_msg:
                raise ServerError(f"Gemini server error: {e}") from e
            elif "connection" in err_msg or "timeout" in err_msg or "network" in err_msg:
                raise NetworkError(f"Gemini network error: {e}") from e

            # Reraise as base AIProviderError if unclassified
            raise AIProviderError(f"Gemini provider error: {e}") from e
