"""
Launcher Skill

Handles launching desktop applications
and websites.
"""

from core.commands import execute_command

from core.skills.base import Skill
from core.skills.intents import Intent


class LauncherSkill(Skill):

    @property
    def name(self) -> str:
        return "launcher"

    @property
    def description(self) -> str:
        return (
            "Launch desktop applications, "
            "open installed programs, "
            "or start websites."
        )

    @property
    def intent(self) -> Intent:
        return Intent.LAUNCHER

    def handle(
        self,
        prompt: str,
    ) -> str | None:
        """
        Launch an application or website.
        """

        response = execute_command(prompt)

        if response is None:
            return "I couldn't find that application."

        if isinstance(response, str) and (
            response.startswith("Opening ") or response.startswith("Closed ")
        ):
            parts = response.split()
            if len(parts) >= 2:
                target_name = parts[1].rstrip(".")
                from core.ai.context import context

                context.record_skill(
                    Intent.LAUNCHER,
                    "launcher",
                    response,
                    target=target_name,
                )

        return response


launcher_skill = LauncherSkill()