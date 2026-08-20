"""
Bing Web Search Provider

Keyless web search provider using standard requests library.
"""

import re
import requests
from core.logger import logger
from core.search.provider import SearchResponse, SearchResult, WebSearchProvider


class BingProvider(WebSearchProvider):

    @property
    def name(self) -> str:
        return "bing"

    def search(
        self,
        query: str,
        max_results: int = 5,
        timeout: float = 5.0,
    ) -> SearchResponse:
        if not query or not query.strip():
            return SearchResponse(
                success=True,
                results=[],
                provider_name=self.name,
            )

        url = "https://www.bing.com/search"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }

        try:
            logger.info(f"BingProvider executing search for: '{query}'")
            resp = requests.get(
                url,
                params={"q": query.strip(), "mkt": "en-US"},
                headers=headers,
                timeout=timeout,
            )

            if resp.status_code == 200:
                results = self._parse_html(resp.text, max_results)
                if results:
                    return SearchResponse(
                        success=True,
                        results=results,
                        provider_name=self.name,
                    )
                return SearchResponse(
                    success=True,
                    results=[],
                    provider_name=self.name,
                )

            return SearchResponse(
                success=False,
                results=[],
                provider_name=self.name,
                error_message=f"HTTP status {resp.status_code}",
            )
        except Exception as e:
            return SearchResponse(
                success=False,
                results=[],
                provider_name=self.name,
                error_message=str(e),
            )

    def _parse_html(self, html: str, max_results: int) -> list[SearchResult]:
        results: list[SearchResult] = []
        blocks = re.findall(
            r'<li[^>]*class="[^"]*b_algo[^"]*"[^>]*>(.*?)</li>',
            html,
            re.DOTALL,
        )

        for block in blocks[:max_results]:
            # Prefer h2 or h3 heading anchor (article title link) over the first
            # anchor in the block (which is typically an icon / breadcrumb link).
            link_m = re.search(
                r'<h[23][^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
                block,
                re.DOTALL,
            )
            # Fall back to any full absolute URL anchor if no heading anchor found
            if not link_m:
                link_m = re.search(
                    r'<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
                    block,
                    re.DOTALL,
                )

            # Prefer .b_lineclamp or .b_caption p for the snippet
            snippet_m = re.search(
                r'<p[^>]*class="[^"]*b_lineclamp[^"]*"[^>]*>(.*?)</p>',
                block,
                re.DOTALL,
            )
            if not snippet_m:
                snippet_m = re.search(
                    r'<p[^>]*class="[^"]*b_caption[^"]*"[^>]*>(.*?)</p>',
                    block,
                    re.DOTALL,
                )
            if not snippet_m:
                snippet_m = re.search(r'<p[^>]*>(.*?)</p>', block, re.DOTALL)

            if link_m:
                raw_url = link_m.group(1)
                raw_title = link_m.group(2)
                snippet = snippet_m.group(1) if snippet_m else ""

                clean_title = self._clean_text(raw_title)
                clean_snippet = self._clean_text(snippet)
                clean_url = self._clean_url(raw_url)

                if clean_title and clean_url:
                    results.append(
                        SearchResult(
                            title=clean_title,
                            url=clean_url,
                            snippet=clean_snippet,
                            source=self._extract_domain(clean_url),
                        )
                    )

        return results

    def _clean_url(self, raw_url: str) -> str:
        if "bing.com/ck/a" in raw_url and "u=a1" in raw_url:
            try:
                import base64
                match = re.search(r"u=a1([a-zA-Z0-9_-]+)", raw_url)
                if match:
                    encoded = match.group(1)
                    padded = encoded + "=" * (-len(encoded) % 4)
                    decoded_bytes = base64.urlsafe_b64decode(padded.encode("ascii"))
                    return decoded_bytes.decode("utf-8", errors="ignore")
            except Exception:
                pass
        return raw_url

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        clean = re.sub(r"<[^>]+>", "", text)
        clean = (
            clean.replace("&quot;", '"')
            .replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&#39;", "'")
            .replace("&nbsp;", " ")
        )
        return " ".join(clean.split())

    def _extract_domain(self, url: str) -> str:
        try:
            from urllib.parse import urlparse
            return urlparse(url).netloc
        except Exception:
            return ""


bing_provider = BingProvider()
