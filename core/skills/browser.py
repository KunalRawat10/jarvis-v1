"""
Browser Skill

Handles browser-related requests.
"""

import webbrowser
from urllib.parse import quote_plus

from core.skills.base import Skill
from core.skills.intents import Intent


class BrowserSkill(Skill):

    @property
    def name(self) -> str:

        return "browser"

    @property
    def description(self) -> str:

        return (
            "Open websites, browse the internet, "
            "or search Google for information."
        )

    @property
    def intent(self) -> Intent:

        return Intent.BROWSER

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        # -----------------------------
        # Open Websites
        # -----------------------------

        websites = {

            "google": "https://google.com",

            "youtube": "https://youtube.com",

            "github": "https://github.com",

            "chatgpt": "https://chatgpt.com",

        }

        for name, url in websites.items():

            if name in text:

                webbrowser.open(url)

                return f"Opening {name.title()}."

        # -----------------------------
        # Google Search
        # -----------------------------

        if text.startswith("search"):

            query = prompt[6:].strip()

            if not query:

                return "What would you like me to search for?"

            url = (
                "https://www.google.com/search?q="
                + quote_plus(query)
            )

            webbrowser.open(url)

            return (
                f"Searching Google for {query}."
            )

        return None


browser_skill = BrowserSkill()