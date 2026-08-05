"""
Base Skill

Every Jarvis skill inherits from this class.
"""

from abc import ABC, abstractmethod

from core.skills.intents import Intent


class Skill(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Human-readable skill name.
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        Semantic description of what the skill does.
        Used by the semantic planner.
        """
        pass

    @property
    @abstractmethod
    def intent(self) -> Intent:
        """
        Intent handled by this skill.
        """
        pass

    @abstractmethod
    def handle(
        self,
        prompt: str,
    ) -> str | None:
        """
        Execute the skill.

        Returns:
            str: Response if successful.
            None: If the skill could not execute.
        """
        pass