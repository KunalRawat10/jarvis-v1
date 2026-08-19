"""
OpenRouter AI Provider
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


class OpenRouterProvider(AIProvider):
    name = "openrouter"
    ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

    def is_configured(self) -> bool:
        api_key = os.getenv("OPENROUTER_API_KEY")
        return bool(api_key and api_key.strip())

    def generate(self, prompt: str) -> str:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key or not api_key.strip():
            raise AuthError("OPENROUTER_API_KEY environment variable is missing or empty.")

        try:
            from config.settings import OPENROUTER_MAX_TOKENS, OPENROUTER_MODEL_NAME
            model_name = OPENROUTER_MODEL_NAME
            max_tokens = OPENROUTER_MAX_TOKENS
        except ImportError:
            model_name = "google/gemini-2.5-flash"
            max_tokens = 8192

        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/KunalRawat10/jarvis-v1",
            "X-Title": "Jarvis Voice Assistant",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }

        try:
            response = requests.post(self.ENDPOINT, headers=headers, json=payload, timeout=15)
        except requests.exceptions.Timeout as e:
            raise NetworkError("OpenRouter request timed out.") from e
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"OpenRouter network error: {e}") from e

        if response.status_code == 200:
            try:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                return content.strip()
            except (KeyError, IndexError, ValueError) as e:
                raise ServerError(f"Malformed response payload from OpenRouter: {e}") from e

        status_code = response.status_code
        err_text = response.text.lower()

        if status_code in (402, 429):
            if "quota" in err_text or "insufficient" in err_text or "credits" in err_text or "tokens" in err_text:
                raise QuotaExhaustedError(f"OpenRouter quota or credit limit exhausted ({status_code}): {response.text}")
            raise RateLimitError("OpenRouter rate limit exceeded.")
        elif status_code in (401, 403):
            raise AuthError("OpenRouter authentication failed.")
        elif status_code == 400:
            raise InvalidRequestError(f"OpenRouter invalid request: {response.text}")
        elif status_code >= 500:
            raise ServerError(f"OpenRouter server error ({status_code}): {response.text}")

        raise AIProviderError(f"OpenRouter unexpected status {status_code}: {response.text}")
