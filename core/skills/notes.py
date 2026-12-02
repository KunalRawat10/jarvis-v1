"""
Notes Skill

Handles note operations.
"""

from core.notes.manager import notes_manager

from core.skills.base import Skill
from core.skills.intents import Intent


class NotesSkill(Skill):

    @property
    def name(self) -> str:

        return "notes"

    @property
    def description(self) -> str:

        return (
            "Create, read, update, delete, "
            "and list notes."
        )

    @property
    def intent(self) -> Intent:

        return Intent.NOTES

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        # -------------------------
        # Create note
        # -------------------------

        if text.startswith("create note"):

            name = prompt[len("create note"):].strip()

            return notes_manager.create_note(
                name
            )

        # -------------------------
        # Read note
        # -------------------------

        if text.startswith("read note"):

            name = prompt[len("read note"):].strip()

            return notes_manager.read_note(
                name
            )

        # -------------------------
        # Write to note
        # -------------------------

        if text.startswith("write "):

            if " to " not in text:

                return (
                    "Usage: write <text> to <note>"
                )

            content, note = prompt[6:].rsplit(
                " to ",
                1,
            )

            return notes_manager.append_note(
                note.strip(),
                content.strip(),
            )

        # -------------------------
        # List notes
        # -------------------------

        if text == "list notes":

            return notes_manager.list_notes()

        return None


notes_skill = NotesSkill()