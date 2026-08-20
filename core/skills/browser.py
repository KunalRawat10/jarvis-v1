"""
Browser Skill

Handles browser-related requests including website navigation,
Google searches, and explicit browser tab control handling.
"""

import re
import webbrowser
from urllib.parse import quote_plus

from core.ai.context import context
from core.logger import logger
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

        text = prompt.lower().strip()

        websites = {
            "google": "https://google.com",
            "youtube": "https://youtube.com",
            "github": "https://github.com",
            "chatgpt": "https://chatgpt.com",
            "reddit": "https://reddit.com",
            "stackoverflow": "https://stackoverflow.com",
            "gmail": "https://mail.google.com",
        }

        # -----------------------------
        # 1. Close Website / Browser Tab requests
        # e.g., "close google", "close the google tab", "close this tab", "close tab"
        # -----------------------------
        close_verbs = ["close", "terminate", "stop", "kill"]
        has_close_verb = any(re.search(r"\b" + verb + r"\b", text) for verb in close_verbs)

        if has_close_verb:
            # Check for specific website target
            for name in websites:
                if re.search(r"\b" + re.escape(name) + r"\b", text):
                    site_title = name.title()
                    logger.info(
                        f"Requested closing browser tab for '{site_title}'. Tab-level control not supported."
                    )
                    reply = f"I can open {site_title}, but I cannot close individual browser tabs directly."
                    context.record_skill(
                        Intent.BROWSER,
                        "browser",
                        reply,
                        target=name,
                    )
                    return reply

            # Generic tab close request
            if re.search(r"\b(tab|tabs|browser\s+tab|current\s+tab|this\s+tab|website)\b", text):
                logger.info("Requested closing generic browser tab. Returning explicit guidance.")
                reply = "I cannot close individual browser tabs directly. You can close the tab with Ctrl+W or close the browser."
                context.record_skill(
                    Intent.BROWSER,
                    "browser",
                    reply,
                )
                return reply

        # -----------------------------
        # 2. Open Websites
        # e.g., "open google", "go to youtube", "open github"
        # -----------------------------
        for name, url in websites.items():
            if re.search(r"\b" + re.escape(name) + r"\b", text):
                logger.info(f"Opening website '{name.title()}': {url}")
                webbrowser.open(url)
                reply = f"Opening {name.title()}."
                context.record_skill(
                    Intent.BROWSER,
                    "browser",
                    reply,
                    target=name.lower(),
                )
                return reply

        # -----------------------------
        # 3. Google Search
        # e.g., "search for python", "search python tutorials"
        # -----------------------------
        if text.startswith("search"):
            query = prompt[6:].strip()
            if not query:
                return "What would you like me to search for?"

            url = "https://www.google.com/search?q=" + quote_plus(query)
            logger.info(f"Opening Google Search for: '{query}' ({url})")
            webbrowser.open(url)
            reply = f"Searching Google for {query}."
            context.record_skill(
                Intent.BROWSER,
                "browser",
                reply,
                target="google",
            )
            return reply

        return None


browser_skill = BrowserSkill()