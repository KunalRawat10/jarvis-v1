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

        self.pending_followup = None

    def is_affirmative_followup(self, prompt: str) -> bool:

        if not self.pending_followup:

            return False

        text = prompt.lower().strip()

        for ch in ".!,?;:":

            text = text.replace(ch, "")

        text = text.strip()

        affirmatives = {

            "yes",

            "yeah",

            "yep",

            "sure",

            "okay",

            "ok",

            "of course",

            "tell me more",

            "go ahead",

        }

        return text in affirmatives

    def is_ai_correction(self, prompt: str) -> bool:
        from core.ai.context import context

        if not context.get_history():
            return False

        text = prompt.lower().strip()
        for ch in ".!,?;:":
            text = text.replace(ch, "")

        import re
        correction_patterns = [
            r"^no[,\s]+i\s+meant\b",
            r"^actually[,\s]+i\s+meant\b",
            r"^i\s+meant\b",
            r"^no[,\s]+the\b",
            r"^no[,\s]+not\b",
        ]

        return any(re.search(pat, text) for pat in correction_patterns)

    def search(

        self,

        prompt: str,

    ) -> str | None:

        if self.is_affirmative_followup(prompt):

            followup_info = self.pending_followup

            self.pending_followup = None

            if followup_info and followup_info.get("type") == "memory_overview":

                facts = followup_info.get("facts", [])

                offset = followup_info.get("offset", 3)

                return fact_formatter.format_remaining(facts, offset=offset)

        self.pending_followup = None

        if self.is_ai_correction(prompt):
            return None

        import re

        text = prompt.lower()

        if not any(

            re.search(r"\b" + re.escape(trigger) + r"\b", text)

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

                phrases = fact_formatter.get_summary_phrases(facts)

                summary_reply = fact_formatter.format_summary(facts)

                if len(phrases) > 3:

                    self.pending_followup = {

                        "type": "memory_overview",

                        "facts": facts,

                        "offset": 3,

                        "prompt": prompt,

                        "response": summary_reply,

                    }

                return summary_reply

            return "I don't think you've told me that yet."

        fact = fact_retriever.retrieve(prompt)

        if fact:

            return fact_formatter.format(fact)

        return None


memory_middleware = MemoryMiddleware()