"""
Memory Skill

Allows the user to interact with
Jarvis's long-term memory.
"""

from core.memory.manager import memory_manager
from core.skills.base import Skill
from core.skills.intents import Intent


class MemorySkill(Skill):

    @property
    def name(self) -> str:
        return "memory"

    @property
    def intent(self) -> Intent:
        return Intent.MEMORY

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        # ---------------------------------
        # Everything
        # ---------------------------------

        if (
            "what do you know" in text
            or "what have you remembered" in text
            or "tell me about me" in text
        ):

            memory = memory_manager.get_all_memory()

            if not memory.strip():

                return (
                    "I don't know anything about you yet."
                )

            return (
                "Here's what I know about you:\n\n"
                + memory
            )

        # ---------------------------------
        # Preferences
        # ---------------------------------

        if "preference" in text:

            memory = memory_manager.retrieve_context(
                "preferences"
            )

            if memory:

                return (
                    "Here are your preferences:\n\n"
                    + memory
                )

            return (
                "I couldn't find any stored preferences."
            )

        # ---------------------------------
        # Projects
        # ---------------------------------

        if "project" in text:

            memory = memory_manager.retrieve_context(
                "projects"
            )

            if memory:

                return (
                    "Here are your projects:\n\n"
                    + memory
                )

            return (
                "I couldn't find any stored projects."
            )

        # ---------------------------------
        # Profile
        # ---------------------------------

        if (
            "profile" in text
            or "who am i" in text
        ):

            memory = memory_manager.retrieve_context(
                "profile"
            )

            if memory:

                return (
                    "Here's your profile:\n\n"
                    + memory
                )

            return (
                "I couldn't find any stored profile information."
            )

        return None


memory_skill = MemorySkill()