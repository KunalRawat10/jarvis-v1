"""
DuckDuckGo Web Search Provider

Keyless web search provider using standard requests library.
"""

import re
from urllib.parse import parse_qs, unquote, urlparse

import requests
from core.logger import logger
from core.search.provider import SearchResponse, SearchResult, WebSearchProvider


class DuckDuckGoProvider(WebSearchProvider):

    @property
    def name(self) -> str:
        return "duckduckgo"

    def search(
        self,
        query: str,
        max_results: int = 5,
        timeout: float = 5.0,
    ) -> SearchResponse:
        """
        Perform DuckDuckGo search using HTTP requests with retries.
        """
        if not query or not query.strip():
            return SearchResponse(
                success=True,
                results=[],
                provider_name=self.name,
            )

        from config.settings import WEB_SEARCH_RETRIES, WEB_SEARCH_RETRY_BACKOFF
        import time

        max_attempts = max(1, WEB_SEARCH_RETRIES + 1)
        backoff = max(0.1, WEB_SEARCH_RETRY_BACKOFF)

        url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
        data = {"q": query.strip()}

        last_error = "Unknown error"

        for attempt in range(1, max_attempts + 1):
            logger.info(
                f"Web search provider '{self.name}' attempt {attempt}/{max_attempts}"
            )
            try:
                response = requests.get(
                    url,
                    params={"q": query.strip()},
                    headers=headers,
                    timeout=timeout,
                )

                if response.status_code == 200:
                    html = response.text
                    results = self._parse_html(html, max_results)
                    return SearchResponse(
                        success=True,
                        results=results,
                        provider_name=self.name,
                    )

                status = response.status_code
                last_error = f"HTTP status {status}"

                if status in (202, 429, 500, 502, 503, 504):
                    logger.warning(
                        f"DuckDuckGo returned HTTP {status}; retrying in {backoff}s "
                        f"(attempt {attempt}/{max_attempts})..."
                    )
                    if attempt < max_attempts:
                        time.sleep(backoff)
                    continue
                else:
                    logger.warning(
                        f"DuckDuckGo returned status code {status}"
                    )
                    break

            except requests.RequestException as e:
                last_error = str(e)
                logger.warning(
                    f"DuckDuckGo search request failed on attempt {attempt}/{max_attempts}: {e}"
                )
                if attempt < max_attempts:
                    time.sleep(backoff)
            except Exception as e:
                last_error = str(e)
                logger.exception(f"Unexpected error during DuckDuckGo search: {e}")
                break

        logger.warning(f"DuckDuckGo search unavailable after {max_attempts} attempts.")
        return SearchResponse(
            success=False,
            results=[],
            provider_name=self.name,
            error_message=last_error,
        )

    def _parse_html(self, html: str, max_results: int) -> list[SearchResult]:
        """
        Extract search result titles, URLs, and snippets from DuckDuckGo HTML.
        """
        results: list[SearchResult] = []

        # Find result blocks
        # DDG HTML structures results in class "result" or "results_links"
        # Each link has class "result__a", snippet has class "result__snippet"
        link_matches = list(
            re.finditer(
                r'<a[^>]*class="[^"]*result__a[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                html,
                re.DOTALL | re.IGNORECASE,
            )
        )

        snippet_matches = list(
            re.finditer(
                r'<(?:a|td|div)[^>]*class="[^"]*result__snippet[^"]*"[^>]*>(.*?)</(?:a|td|div)>',
                html,
                re.DOTALL | re.IGNORECASE,
            )
        )

        for i in range(min(len(link_matches), max_results)):
            raw_url = link_matches[i].group(1)
            raw_title = link_matches[i].group(2)

            snippet = ""
            if i < len(snippet_matches):
                snippet = snippet_matches[i].group(1)

            # Clean URL
            clean_url = self._clean_url(raw_url)
            clean_title = self._clean_text(raw_title)
            clean_snippet = self._clean_text(snippet)

            if clean_url and clean_title:
                results.append(
                    SearchResult(
                        title=clean_title,
                        url=clean_url,
                        snippet=clean_snippet,
                    )
                )

        return results

    def _clean_url(self, raw_url: str) -> str:
        """
        Clean DDG redirect URLs (e.g., //duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com)
        """
        if "uddg=" in raw_url:
            try:
                parsed = urlparse(raw_url)
                query_params = parse_qs(parsed.query)
                if "uddg" in query_params:
                    return query_params["uddg"][0]
            except Exception:
                pass

        if raw_url.startswith("//"):
            return "https:" + raw_url
        return unquote(raw_url)

    def _clean_text(self, text: str) -> str:
        """
        Strip HTML tags and normalize whitespace.
        """
        if not text:
            return ""
        # Remove HTML tags
        clean = re.sub(r"<[^>]+>", "", text)
        # Unescape common HTML entities
        clean = (
            clean.replace("&quot;", '"')
            .replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&#39;", "'")
            .replace("&nbsp;", " ")
        )
        # Normalize spaces
        clean = " ".join(clean.split())
        return clean
