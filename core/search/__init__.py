"""
Core Web Search Package
"""

from core.search.provider import SearchResponse, SearchResult, WebSearchProvider
from core.search.duckduckgo import DuckDuckGoProvider
from core.search.service import web_search_service, WebSearchService

__all__ = [
    "SearchResponse",
    "SearchResult",
    "WebSearchProvider",
    "DuckDuckGoProvider",
    "web_search_service",
    "WebSearchService",
]
