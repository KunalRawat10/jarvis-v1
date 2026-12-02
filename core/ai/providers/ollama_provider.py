"""
Ollama AI Provider (Local / Offline Fallback)
"""

import os
import requests
from core.ai.exceptions import (
    AIProviderError,
    InvalidRequestError,
    NetworkError,
    ServerError,
)
from core.ai.providers.base import AIProvider


class OllamaProvider(AIProvider):
    name = "ollama"

    def _get_base_url(self) -> str:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        return base_url.rstrip("/")

    def is_configured(self) -> bool:
        # Ollama is a local service, default URL is set
        return True

    def check_availability(self) -> str:
        """
        Lightweight ping check to Ollama server endpoint without model generation.
        """
        base_url = self._get_base_url()
        endpoint = f"{base_url}/api/tags"
        try:
            response = requests.get(endpoint, timeout=1.0)
            if response.status_code == 200:
                return "available"
        except requests.exceptions.RequestException:
            pass
        return "unavailable"

    def generate(self, prompt: str) -> str:
        base_url = self._get_base_url()
        endpoint = f"{base_url}/api/generate"

        try:
            from config.settings import OLLAMA_MODEL_NAME
            model_name = OLLAMA_MODEL_NAME
        except ImportError:
            model_name = "llama3.2"

        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,
        }

        try:
            # Low timeout (5 seconds) so if Ollama is not running locally, it fails fast
            response = requests.post(endpoint, json=payload, timeout=5)
        except requests.exceptions.Timeout as e:
            raise NetworkError("Ollama request timed out.") from e
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Ollama local connection failed: {e}") from e

        if response.status_code == 200:
            try:
                data = response.json()
                content = data.get("response", "")
                return content.strip()
            except (KeyError, ValueError) as e:
                raise ServerError(f"Malformed response payload from Ollama: {e}") from e

        status_code = response.status_code

        if status_code == 400 or status_code == 404:
            raise InvalidRequestError(f"Ollama invalid request or model not found ({status_code}): {response.text}")
        elif status_code >= 500:
            raise ServerError(f"Ollama server error ({status_code}): {response.text}")

        raise AIProviderError(f"Ollama unexpected status {status_code}: {response.text}")
