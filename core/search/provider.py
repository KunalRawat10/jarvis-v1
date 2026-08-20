"""
Web Search Provider Interface
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source: str = ""

    def __post_init__(self):
        if not self.source:
            # Extract domain from URL if source is not provided
            from urllib.parse import urlparse
            try:
                parsed = urlparse(self.url)
                self.source = parsed.netloc or self.url
            except Exception:
                self.source = self.url


@dataclass
class SearchResponse:
    success: bool
    results: list[SearchResult]
    provider_name: str
    error_message: str = ""

    def __iter__(self):
        return iter(self.results)

    def __len__(self):
        return len(self.results)


class WebSearchProvider(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Provider identifier name.
        """
        pass

    @abstractmethod
    def search(
        self,
        query: str,
        max_results: int = 5,
        timeout: float = 5.0,
    ) -> SearchResponse:
        """
        Perform a web search for the query and return structured search response.
        """
        pass
