"""
Calculator Skill

Performs arithmetic locally without
using AI.
"""

import re

from core.skills.base import Skill
from core.skills.intents import Intent


class CalculatorSkill(Skill):

    @property
    def name(self) -> str:

        return "calculator"

    @property
    def description(self) -> str:

        return (
            "Perform mathematical calculations "
            "and evaluate arithmetic expressions."
        )

    @property
    def intent(self) -> Intent:

        return Intent.CALCULATOR

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower().strip()

        # -------------------------
        # Structural English operations
        # -------------------------
        text = re.sub(r"\bdivide\s+(.+?)\s+by\s+(.*)", r"\1 / \2", text, flags=re.IGNORECASE)
        text = re.sub(r"\bmultiply\s+(.+?)\s+by\s+(.*)", r"\1 * \2", text, flags=re.IGNORECASE)
        text = re.sub(r"\badd\s+(.+?)\s+to\s+(.*)", r"\1 + \2", text, flags=re.IGNORECASE)
        text = re.sub(r"\bsubtract\s+(.+?)\s+from\s+(.*)", r"\2 - \1", text, flags=re.IGNORECASE)

        # -------------------------
        # Normalize operators
        # -------------------------

        replacements = {
            "multiplied by": "*",
            "divided by": "/",
            "plus": "+",
            "minus": "-",
            "times": "*",
            "multiply": "*",
            "divide": "/",
            "add": "+",
            "subtract": "-",
            "x": "*",
        }

        pronouns = [
            "the result",
            "the answer",
            "that",
            "it",
            "result",
            "answer",
            "ans",
        ]

        has_pronoun = any(
            re.search(r"\b" + re.escape(p) + r"\b", text)
            for p in pronouns
        )

        # Check relative math ops at start of text
        temp_replaced = text
        for old, new in replacements.items():
            temp_replaced = temp_replaced.replace(old, new)
        trimmed = re.sub(r"^(now|then|please|by|\s)+", "", temp_replaced).strip()

        is_relative_op = (
            bool(re.match(r"^[\+\-\*/]", trimmed))
            or text.startswith(
                (
                    "divide",
                    "divided",
                    "multiply",
                    "multiplied",
                    "plus",
                    "minus",
                    "times",
                    "add",
                    "subtract",
                )
            )
        )

        from core.ai.context import context
        last_res = context.get_last_skill_result()

        if has_pronoun or is_relative_op:
            if last_res is None:
                return "I couldn't calculate that."

            for p in sorted(pronouns, key=len, reverse=True):
                pattern = r"\b" + re.escape(p) + r"\b"
                text = re.sub(pattern, str(last_res), text)

            for old, new in replacements.items():
                text = text.replace(old, new)

            cleaned_start = re.sub(r"^(now|then|please|by|\s)+", "", text).strip()
            if re.match(r"^[\+\-\*/]", cleaned_start):
                text = f"{last_res} {cleaned_start}"
        else:
            for old, new in replacements.items():
                text = text.replace(old, new)

        # -------------------------
        # Keep only math characters
        # -------------------------

        expression = re.sub(

            r"[^0-9+\-*/(). ]",

            "",

            text,

        ).strip()

        if not expression:

            return None

        try:

            result = eval(

                expression,

                {"__builtins__": {}},

                {},

            )

            if isinstance(result, float):
                result = round(result, 6)
                if result.is_integer() and "/" not in expression:
                    result = int(result)
            elif isinstance(result, int):
                result = int(result)

            context.record_skill(
                Intent.CALCULATOR,
                "calculator",
                result,
            )

            return f"The answer is {result}."

        except Exception:

            return "I couldn't calculate that."


calculator_skill = CalculatorSkill()