"""
Memory Middleware

Checks whether a prompt is likely asking
about the user's stored memory.
"""

from core.memory.fact_formatter import fact_formatter
from core.memory.fact_retriever import fact_retriever


class MemoryMiddleware:

    def __init__(self):

        self.triggers = [

            "my",
            "me",
            "i",
            "mine",

            "birthday",
            "editor",
            "ide",
            "language",
            "project",
            "projects",
            "learning",
            "learn",
            "like",
            "likes",
            "favorite",
            "preferences",
            "preference",

            "who am i",
            "what do i",
            "what is my",
            "what's my",
            "when is my",
            "tell me about me",
        ]

    def search(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        if not any(
            trigger in text
            for trigger in self.triggers
        ):
            return None

        overview_phrases = [
            "what do you know about me",
            "what do you remember about me",
            "tell me what you know",
            "what have you remembered",
            "tell me about me",
            "who am i",
        ]

        if any(phrase in text for phrase in overview_phrases):

            from core.memory.fact_parser import fact_parser

            facts = fact_parser.parse_memory()

            if facts:

                return fact_formatter.format_summary(facts)

            return "I don't think you've told me that yet."

        fact = fact_retriever.retrieve(prompt)

        if fact:

            return fact_formatter.format(fact)

        from core.memory.fact_parser import fact_parser

        facts = fact_parser.parse_memory()

        if facts:

            return fact_formatter.format_summary(facts)

        return "I don't think you've told me that yet."


memory_middleware = MemoryMiddleware()