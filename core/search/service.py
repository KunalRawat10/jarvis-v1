"""
Web Search Service

High-level interface for performing web searches in Jarvis.
"""

from config.settings import WEB_SEARCH_MAX_RESULTS, WEB_SEARCH_TIMEOUT
from core.logger import logger
from core.search.bing import BingProvider
from core.search.duckduckgo import DuckDuckGoProvider
from core.search.provider import SearchResponse, SearchResult, WebSearchProvider


class WebSearchService:

    def __init__(
        self,
        provider: WebSearchProvider | list[WebSearchProvider] | None = None,
    ):
        if provider is None:
            self.providers = [BingProvider(), DuckDuckGoProvider()]
        elif isinstance(provider, list):
            self.providers = provider
        else:
            self.providers = [provider]

        provider_names = [p.name for p in self.providers]
        logger.info(
            f"WebSearchService initialized with providers: {provider_names}"
        )

    def search(
        self,
        query: str,
        max_results: int | None = None,
        timeout: float | None = None,
    ) -> SearchResponse:
        """
        Execute web search with multi-provider fallback and return SearchResponse.
        """
        if not query or not query.strip():
            return SearchResponse(
                success=True,
                results=[],
                provider_name="none",
            )

        limit = max_results if max_results is not None else WEB_SEARCH_MAX_RESULTS
        req_timeout = timeout if timeout is not None else WEB_SEARCH_TIMEOUT

        # Clamp limits for safety
        limit = max(1, min(limit, 10))
        req_timeout = max(1.0, min(req_timeout, 30.0))

        logger.info(f"Executing web search for query: '{query}' (limit={limit})")

        last_error = "No search providers configured"
        for p in self.providers:
            try:
                logger.info(f"Trying web search provider '{p.name}'...")
                res = p.search(
                    query=query,
                    max_results=limit,
                    timeout=req_timeout,
                )
                if res.success:
                    logger.info(
                        f"Web search provider '{p.name}' succeeded with {len(res.results)} results."
                    )
                    return res
                last_error = res.error_message
                logger.warning(
                    f"Web search provider '{p.name}' failed: {res.error_message}. Trying next provider..."
                )
            except Exception as e:
                last_error = str(e)
                logger.exception(f"Unexpected error in search provider '{p.name}': {e}")

        logger.warning("All web search providers unavailable.")
        return SearchResponse(
            success=False,
            results=[],
            provider_name="none",
            error_message=last_error,
        )


web_search_service = WebSearchService()
