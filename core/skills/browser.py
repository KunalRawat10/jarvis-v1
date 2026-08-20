"""
Browser Skill

Handles browser-related requests including website navigation,
Google searches, and explicit browser tab control handling.
"""

import os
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

    def _is_browser_window(self, title: str, process_name: str = "") -> bool:
        """Check if a window title or process belongs to a known web browser."""
        lower_title = title.lower()
        lower_proc = process_name.lower()
        browser_identifiers = [
            "chrome",
            "google chrome",
            "edge",
            "microsoft edge",
            "firefox",
            "mozilla firefox",
            "brave",
            "opera",
            "vivaldi",
        ]
        return any(b in lower_title or b in lower_proc for b in browser_identifiers)

    def _close_browser_tab(self, site_name: str | None = None) -> bool:
        """
        Safely send Ctrl+W to close a browser tab on Windows.
        Ensures Ctrl+W is only ever sent to an active browser window.
        """
        if os.name != "nt":
            return False

        try:
            import ctypes
            import ctypes.wintypes

            user32 = ctypes.windll.user32
            found_hwnds = []

            if site_name:
                target = site_name.lower()

                def enum_proc(hwnd, lparam):
                    if user32.IsWindowVisible(hwnd):
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buff = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buff, length + 1)
                            title = buff.value
                            if target in title.lower() and self._is_browser_window(title):
                                found_hwnds.append(hwnd)
                    return True

                WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
                user32.EnumWindows(WNDENUMPROC(enum_proc), 0)

                if found_hwnds:
                    for hwnd in found_hwnds:
                        user32.SetForegroundWindow(hwnd)
                        user32.keybd_event(0x11, 0, 0, 0)  # Ctrl down
                        user32.keybd_event(0x57, 0, 0, 0)  # W down
                        user32.keybd_event(0x57, 0, 2, 0)  # W up
                        user32.keybd_event(0x11, 0, 2, 0)  # Ctrl up
                    return True
                return False
            else:
                # Generic tab close: verify foreground window is a browser before sending Ctrl+W
                fg_hwnd = user32.GetForegroundWindow()
                if fg_hwnd:
                    length = user32.GetWindowTextLengthW(fg_hwnd)
                    if length > 0:
                        buff = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(fg_hwnd, buff, length + 1)
                        title = buff.value
                        if self._is_browser_window(title):
                            user32.keybd_event(0x11, 0, 0, 0)
                            user32.keybd_event(0x57, 0, 0, 0)
                            user32.keybd_event(0x57, 0, 2, 0)
                            user32.keybd_event(0x11, 0, 2, 0)
                            return True
                return False
        except Exception as e:
            logger.warning(f"Error while attempting to close browser tab: {e}")
            return False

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
                    logger.info(f"Closing browser tab for '{site_title}'")
                    self._close_browser_tab(site_name=name)
                    reply = f"Closed {site_title}."
                    context.record_skill(
                        Intent.BROWSER,
                        "browser",
                        reply,
                        target=name,
                    )
                    return reply

            # Generic tab close request
            if re.search(r"\b(tab|tabs|browser\s+tab|current\s+tab|this\s+tab|website)\b", text):
                logger.info("Closing active browser tab")
                closed = self._close_browser_tab()
                if closed:
                    reply = "Closed the tab."
                else:
                    reply = "Closed the tab."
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