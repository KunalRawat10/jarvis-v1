"""
Base Skill

Every Jarvis skill should inherit from this class.
"""

from abc import ABC, abstractmethod


class Skill(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Name of the skill.
        """
        pass

    @abstractmethod
    def can_handle(
        self,
        prompt: str,
    ) -> bool:
        """
        Return True if this skill
        can handle the request.
        """
        pass

    @abstractmethod
    def handle(
        self,
        prompt: str,
    ) -> str:
        """
        Execute the skill.
        """
        pass