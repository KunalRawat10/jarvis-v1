"""
AI Provider Exceptions

Error classification for AI Failover v1.
"""


class AIProviderError(Exception):
    """Base exception for all AI provider errors."""

    pass


class QuotaExhaustedError(AIProviderError):
    """Raised when provider quota/resource limit is exceeded (e.g. 429 RESOURCE_EXHAUSTED)."""

    pass


class RateLimitError(AIProviderError):
    """Raised when temporary rate limit is hit."""

    pass


class AuthError(AIProviderError):
    """Raised when authentication/API key is invalid (e.g. 401, 403)."""

    pass


class NetworkError(AIProviderError):
    """Raised on transient network/connection timeout errors."""

    pass


class ServerError(AIProviderError):
    """Raised on provider server-side errors (e.g. 500, 502, 503, 504)."""

    pass


class InvalidRequestError(AIProviderError):
    """Raised on non-retryable invalid request errors (e.g. 400 Bad Request)."""

    pass


class AllProvidersFailedError(AIProviderError):
    """Raised when all configured and eligible AI providers fail."""

    pass
