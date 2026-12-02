"""
Skill Registry

Central registry for every Jarvis skill.
"""

from core.logger import logger
from core.skills.base import Skill
from core.skills.intents import Intent


class SkillRegistry:

    def __init__(self):

        self._skills: dict[Intent, Skill] = {}

    def register(
        self,
        skill: Skill,
    ) -> None:
        """
        Register a skill.
        """

        self._skills[skill.intent] = skill

        logger.info(
            f"Registered skill: {skill.name}"
        )

    def get(
        self,
        intent: Intent,
    ) -> Skill | None:
        """
        Return the skill that owns an intent.
        """

        return self._skills.get(intent)

    def execute(
        self,
        intent: Intent,
        prompt: str,
    ) -> str | None:
        """
        Execute the appropriate skill.
        """

        skill = self.get(intent)

        if skill is None:

            return None

        return skill.handle(prompt)

    def all_skills(self) -> list[Skill]:
        """
        Return every registered skill.
        """

        return list(self._skills.values())

    def list_skills(
        self,
    ) -> list[str]:

        return sorted(

            skill.name

            for skill in self._skills.values()

        )


registry = SkillRegistry()