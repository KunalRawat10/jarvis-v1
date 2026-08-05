"""
Intent Classifier

Classifies user requests into high-level intents
using weighted keyword scoring.
"""

from core.skills.intents import Intent


class IntentClassifier:

    def __init__(self):

        self.rules = {

            Intent.LAUNCHER: {

                "open": 1,
                "launch": 2,
                "start": 1,
                "run": 1,

            },

            Intent.BROWSER: {

                "google": 3,
                "youtube": 3,
                "github": 3,
                "website": 2,
                "browse": 2,
                "search": 2,

            },

            Intent.MEMORY: {

                "remember": 3,
                "forget": 3,
                "my name": 3,
                "favorite": 2,
                "who am i": 3,

            },

            Intent.CALCULATOR: {

                "calculate": 3,
                "plus": 2,
                "minus": 2,
                "multiply": 2,
                "divide": 2,
                "+": 2,
                "-": 2,
                "*": 2,
                "/": 2,

            },

            Intent.FILESYSTEM: {

                "file": 3,
                "folder": 3,
                "directory": 3,
                "rename": 2,
                "delete": 2,

            },

        }

    def classify(self, text: str) -> Intent:

        text = text.lower().strip()

        scores = {}

        for intent in self.rules:

            scores[intent] = 0

        for intent, keywords in self.rules.items():

            for keyword, weight in keywords.items():

                if keyword in text:

                    scores[intent] += weight

        best_intent = max(
            scores,
            key=scores.get,
        )

        if scores[best_intent] == 0:

            return Intent.AI

        return best_intent


classifier = IntentClassifier()