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

                "what do you know about me": 5,
                "what do you know about my": 5,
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

            },

            # ---------------------------------
            # Filesystem
            # ---------------------------------

            Intent.FILESYSTEM: {

                "file": 3,
                "folder": 3,
                "directory": 3,

                "rename": 5,
                "re-name": 5,
                "re name": 5,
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

        import re

        # ---------------------------------
        # Contextual close/action reference (Launcher)
        # e.g., "close it", "close chrome", "kill notepad"
        # ---------------------------------
        close_verbs = ["close", "terminate", "stop", "kill"]
        if any(re.search(r"\b" + verb + r"\b", text) for verb in close_verbs):
            from core.ai.context import context

            last_target = context.get_last_action_target()
            known_targets = ["chrome", "notepad", "calculator"]

            has_pronoun = any(
                re.search(r"\b" + p + r"\b", text)
                for p in ["it", "that", "app", "application", "program"]
            )
            has_known_target = any(
                re.search(r"\b" + target + r"\b", text)
                for target in known_targets
            )

            if (has_pronoun and last_target is not None) or has_known_target:
                scores[Intent.LAUNCHER] += 5
                best_intent = max(
                    scores,
                    key=scores.get,
                )

        # ---------------------------------
        # Calculator Intent Detection
        # e.g., "25 plus 4", "now divide that by 5", "plus 10", "minus 3", "add 5", "subtract 2"
        # ---------------------------------
        from core.ai.context import context
        last_res = context.get_last_skill_result()

        has_calc_word = "calculate" in text
        has_number = bool(re.search(r"\b\d+(\.\d+)?\b", text))
        has_pronoun = any(
            re.search(r"\b" + p + r"\b", text)
            for p in ["that", "it", "result", "answer", "ans"]
        )
        has_math_op = any(
            re.search(r"\b" + op + r"\b", text) if op.isalpha() else (op in text)
            for op in [
                "plus",
                "minus",
                "times",
                "divide",
                "divided",
                "multiply",
                "multiplied",
                "add",
                "subtract",
                "+",
                "-",
                "*",
                "/",
            ]
        )

        number_count = len(re.findall(r"\b\d+(\.\d+)?\b", text))

        if has_calc_word or (has_math_op and number_count >= 2):
            scores[Intent.CALCULATOR] += 5
            best_intent = max(
                scores,
                key=scores.get,
            )
        elif last_res is not None and has_math_op and (has_number or has_pronoun):
            scores[Intent.CALCULATOR] += 5
            best_intent = max(
                scores,
                key=scores.get,
            )

        # ---------------------------------
        # Open file extension detection:
        # e.g., open hello.text, open report.pdf
        # ---------------------------------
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