"""
Browser utility functions.
"""

import webbrowser
from urllib.parse import quote_plus

from core.logger import logger


def open_url(url: str) -> bool:
    """
    Open a URL in the user's default browser.
    """

    try:
        logger.info(f"Opening URL: {url}")
        webbrowser.open(url)
        return True

    except Exception as e:
        logger.error(f"Failed to open URL: {e}")
        return False


def encode_query(query: str) -> str:
    """
    URL-encode a search query.
    """

    return quote_plus(query.strip())