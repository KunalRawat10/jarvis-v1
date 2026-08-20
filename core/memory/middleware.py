"""
Memory Middleware

Checks whether a prompt is likely asking
about the user's stored memory.
"""

import re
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
            "dog",
            "cat",
            "pet",
            "pets",

            "who am i",
            "what do i",
            "what is my",
            "what's my",
            "when is my",
            "tell me about me",
        ]

        self.pending_followup = None

    def process_write(self, prompt: str) -> str | None:
        """
        Check if the prompt is a deterministic memory write.
        If extracted, saves to canonical storage, invalidates vector index,
        and returns local confirmation without calling AI.
        """
        from core.memory.extractor import extractor

        extracted = extractor.extract(prompt)
        if not extracted:
            return None

        from core.memory.storage import storage
        from core.memory.vector_index import vector_index

        for mem in extracted:
            storage.save_memory(
                mem["category"],
                mem["filename"],
                mem["field"],
                mem["value"],
            )

        vector_index.invalidate()

        first_mem = extracted[0]
        field_name = first_mem["field"].replace("_", " ")
        val = first_mem["value"]

        if "name" in field_name:
            return f"I'll remember that your {field_name} is {val}."
        elif field_name in ("likes", "like"):
            return f"I'll remember that you like {val}."
        elif field_name in ("city", "location"):
            return f"I'll remember that you live in {val}."
        return "I've remembered that."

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

        correction_patterns = [
            r"^no[,\s]+i\s+meant\b",
            r"^actually[,\s]+i\s+meant\b",
            r"^i\s+meant\b",
            r"^no[,\s]+the\b",
            r"^no[,\s]+not\b",
        ]

        return any(re.search(pat, text) for pat in correction_patterns)

    def is_memory_query(self, prompt: str) -> bool:
        """
        Determine if a prompt is specifically asking about user's personal memory/preferences.
        Returns False for general knowledge questions (e.g. "What is Python?").
        """
        text = prompt.lower().strip()
        for ch in ".?!,;:":
            text = text.replace(ch, "")

        memory_patterns = [
            r"^(?:what\s+is|what\'?s|when\s+is|where\s+is|who\s+is|which\s+is|tell\s+me)\s+(?:about\s+)?my\b",
            r"\b(?:do\s+you|can\s+you|did\s+you)\s+(?:remember|recall|know)\s+(?:about\s+)?(?:me|my|what\s+i)\b",
            r"\b(?:what\s+do\s+you|what\s+have\s+you)\s+(?:remember|remembered|know|recalled)\s+about\s+(?:me|my|myself)\b",
            r"\b(?:what\s+have\s+i|what\s+did\s+i)\s+told?\s+you\s+about\s+(?:me|my|myself|my\s+\w+)\b",
            r"\b(?:who\s+am\s+i|tell\s+me\s+about\s+me|tell\s+me\s+about\s+myself)\b",
            r"\bmy\s+(?:favorite|favourite|preferred|preference|preferences|dog|cat|pet|pets|birthday|age|editor|ide|stack|project|projects|hobby|hobbies|email|phone|city|name)\b",
            r"\bwhat\s+(?:is|are)\s+my\b",
            r"\bwhat\s+do\s+you\s+know\s+about\s+me\b",
            r"\bwhat\s+do\s+you\s+remember\s+about\s+me\b",
        ]

        return any(re.search(pat, text) for pat in memory_patterns)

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

        text = prompt.lower()

        # Check trigger keywords
        has_trigger = any(
            re.search(r"\b" + re.escape(trigger) + r"\b", text)
            for trigger in self.triggers
        )

        if not has_trigger:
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

        # Retrieve specific fact
        fact = fact_retriever.retrieve(prompt)

        if fact:
            return fact_formatter.format(fact)

        # If this is specifically a personal memory query and no fact was found,
        # return a deterministic absent-memory response to prevent AI fallback.
        if self.is_memory_query(prompt):
            return "I don't have that saved in my memory."

        return None


memory_middleware = MemoryMiddleware()