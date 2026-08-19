"""
Intent Classifier

Classifies user requests into high-level intents
using weighted keyword scoring.
"""

from core.skills.intents import Intent


class IntentClassifier:

    def __init__(self):

        self.rules = {

            # ---------------------------------
            # Launcher
            # ---------------------------------

            Intent.LAUNCHER: {

                "open": 3,
                "launch": 3,
                "start": 2,
                "run": 2,

            },

            # ---------------------------------
            # Browser
            # ---------------------------------

            Intent.BROWSER: {

                "search": 3,
                "google": 3,
                "youtube": 3,
                "github": 3,
                "website": 2,
                "browse": 2,
                "stackoverflow": 3,
                "reddit": 3,

            },

            # ---------------------------------
            # Memory
            # ---------------------------------

            Intent.MEMORY: {

                "remember": 5,
                "forget": 5,

                "what do you know": 5,
                "what have you remembered": 5,

                "tell me about me": 5,

                "who am i": 5,

                "my name": 3,

                "favorite": 2,

                "preference": 3,
                "preferences": 3,

                "project": 3,
                "projects": 3,

                "birthday": 3,

            },

            # ---------------------------------
            # Calculator
            # ---------------------------------

            Intent.CALCULATOR: {

                "calculate": 5,

                "plus": 3,
                "minus": 3,
                "multiply": 3,
                "multiplied": 3,
                "times": 3,
                "divide": 3,
                "divided": 3,

                "+": 3,
                "-": 3,
                "*": 3,
                "/": 3,

            },

            # ---------------------------------
            # Filesystem
            # ---------------------------------

            Intent.FILESYSTEM: {

                "file": 3,
                "folder": 3,
                "directory": 3,

                "rename": 3,
                "re-name": 3,
                "re name": 3,
                "delete": 3,
                "copy": 3,
                "move": 3,
                "create": 5,

                "desktop": 6,
                "downloads": 6,
                "documents": 6,
                "pictures": 6,

            },

            # ---------------------------------
            # Notes
            # ---------------------------------

            Intent.NOTES: {

                "note": 6,
                "notes": 6,

                "create note": 10,
                "read note": 10,
                "list notes": 10,

                "write note": 10,
                "append note": 10,
                "delete note": 10,

            },

        }

    def classify(
        self,
        text: str,
    ) -> Intent:

        text = text.lower().strip()

        scores = {

            intent: 0

            for intent in self.rules

        }

        for intent, keywords in self.rules.items():

            for keyword, weight in keywords.items():

                if keyword in text:

                    scores[intent] += weight

        best_intent = max(
            scores,
            key=scores.get,
        )

        # ---------------------------------
        # Open file extension detection:
        # e.g., open hello.text, open report.pdf
        # ---------------------------------
        import re

        if text.startswith("open "):

            if re.search(r"\b[a-zA-Z0-9_-]+\.[a-zA-Z0-9]{1,10}\b", text):

                if not re.search(r"\.(?:com|org|net|io|gov|edu)\b", text):

                    scores[Intent.FILESYSTEM] += 5

                    best_intent = max(
                        scores,
                        key=scores.get,
                    )

        if scores[best_intent] == 0:

            return Intent.AI

        return best_intent


classifier = IntentClassifier()