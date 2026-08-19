"""
Groq AI Provider
"""

import os
import requests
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


class GroqProvider(AIProvider):
    name = "groq"
    ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

    def is_configured(self) -> bool:
        api_key = os.getenv("GROQ_API_KEY")
        return bool(api_key and api_key.strip())

    def generate(self, prompt: str) -> str:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key or not api_key.strip():
            raise AuthError("GROQ_API_KEY environment variable is missing or empty.")

        try:
            from config.settings import GROQ_MODEL_NAME
            model_name = GROQ_MODEL_NAME
        except ImportError:
            model_name = "llama-3.1-8b-instant"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
        }

        try:
            response = requests.post(self.ENDPOINT, headers=headers, json=payload, timeout=15)
        except requests.exceptions.Timeout as e:
            raise NetworkError("Groq request timed out.") from e
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Groq network error: {e}") from e

        if response.status_code == 200:
            try:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                return content.strip()
            except (KeyError, IndexError, ValueError) as e:
                raise ServerError(f"Malformed response payload from Groq: {e}") from e

        status_code = response.status_code
        err_text = response.text.lower()

        if status_code == 429:
            if "quota" in err_text or "insufficient_quota" in err_text:
                raise QuotaExhaustedError("Groq quota exhausted.")
            raise RateLimitError("Groq rate limit exceeded.")
        elif status_code in (401, 403) or "model_not_found" in err_text or "access" in err_text:
            raise AuthError(f"Groq authentication or model access error ({status_code}): {response.text}")
        elif status_code == 400:
            raise InvalidRequestError(f"Groq invalid request ({status_code}): {response.text}")
        elif status_code >= 500:
            raise ServerError(f"Groq server error ({status_code}): {response.text}")

        raise AIProviderError(f"Groq unexpected status {status_code}: {response.text}")
