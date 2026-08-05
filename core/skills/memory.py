"""
Memory Skill

Answers questions using
Jarvis's structured fact memory.
"""

from core.memory.fact_formatter import fact_formatter
from core.memory.fact_retriever import fact_retriever
from core.skills.base import Skill
from core.skills.intents import Intent


class MemorySkill(Skill):

    @property
    def name(self):
        return "memory"

    @property
    def intent(self):
        return Intent.MEMORY

    def handle(
        self,
        prompt: str,
    ):

        fact = fact_retriever.retrieve(
            prompt
        )

        if not fact:

            return (
                "I couldn't find anything about that."
            )

        return fact_formatter.format(
            fact
        )


memory_skill = MemorySkill()