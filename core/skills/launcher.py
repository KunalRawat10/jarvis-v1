"""
Launcher Skill

Handles launching desktop applications and websites.
"""

from core.skills.base import Skill
from core.commands import execute_command


class LauncherSkill(Skill):

    @property
    def name(self) -> str:
        return "launcher"

    def can_handle(
        self,
        prompt: str,
    ) -> bool:

        prompt = prompt.lower()

        return (
            prompt.startswith("open ")
            or prompt.startswith("launch ")
        )

    def handle(
        self,
        prompt: str,
    ) -> str:

        response = execute_command(prompt)

        if response is None:

            return (
                "I couldn't find that application."
            )

        return response