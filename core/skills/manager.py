"""
Skill Manager

Registers skills and routes requests
to the appropriate skill.
"""

from core.logger import logger


class SkillManager:

    def __init__(self):

        self.skills = []

    def register(self, skill):

        self.skills.append(skill)

        logger.info(
            f"Registered skill: {skill.name}"
        )

    def handle(self, prompt: str):

        for skill in self.skills:

            if skill.can_handle(prompt):

                logger.info(
                    f"Using skill: {skill.name}"
                )

                return True, skill.handle(prompt)

        return False, None

    def list_skills(self):

        return [
            skill.name
            for skill in self.skills
        ]


skill_manager = SkillManager()
