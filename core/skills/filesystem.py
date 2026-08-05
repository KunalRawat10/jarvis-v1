"""
Filesystem Skill

Handles file and folder operations.
"""

from core.filesystem.manager import filesystem_manager

from core.skills.base import Skill
from core.skills.intents import Intent


class FilesystemSkill(Skill):

    @property
    def name(self) -> str:

        return "filesystem"

    @property
    def description(self) -> str:

        return (
            "Create, delete, rename, move, "
            "copy, and open files or folders."
        )

    @property
    def intent(self) -> Intent:

        return Intent.FILESYSTEM

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        return filesystem_manager.handle(
            prompt
        )


filesystem_skill = FilesystemSkill()