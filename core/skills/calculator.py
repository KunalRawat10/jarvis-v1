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

        text = prompt.lower()

        # -------------------------
        # Normalize operators
        # -------------------------

        replacements = {

            "plus": "+",

            "minus": "-",

            "times": "*",

            "multiply": "*",

            "multiplied by": "*",

            "x": "*",

            "divide": "/",

            "divided by": "/",

        }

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

            return f"The answer is {result}."

        except Exception:

            return "I couldn't calculate that."


calculator_skill = CalculatorSkill()