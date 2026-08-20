"""
Intent Definitions

Every user request is classified into
one high-level intent.
"""

from enum import Enum


class Intent(Enum):

    # -------------------------
    # Local Skills
    # -------------------------

    LAUNCHER = "launcher"

    BROWSER = "browser"

    CALCULATOR = "calculator"

    MEMORY = "memory"

    FILESYSTEM = "filesystem"

    MEDIA = "media"

    NOTES = "notes"

    SYSTEM = "system"

    WEB_SEARCH = "web_search"

    IGNORE = "ignore"

    # -------------------------
    # AI Fallback
    # -------------------------

    AI = "ai"