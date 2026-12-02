"""
Notes Manager

Performs note operations
for the Notes Skill.
"""

from pathlib import Path


class NotesManager:
    """
    Handles all note operations.
    """

    def __init__(self):

        self.notes_dir = Path("notes")

        self.notes_dir.mkdir(
            exist_ok=True
        )

    def create_note(
        self,
        name: str,
    ) -> str:
        """
        Create a new markdown note.
        """

        name = name.strip()

        if not name:

            return "Please provide a note name."

        note = self.notes_dir / f"{name}.md"

        if note.exists():

            return f"Note '{name}' already exists."

        note.touch()

        return f"Created note '{name}'."

    def read_note(
        self,
        name: str,
    ) -> str:
        """
        Read a markdown note.
        """

        name = name.strip()

        if not name:

            return "Please provide a note name."

        note = self.notes_dir / f"{name}.md"

        if not note.exists():

            return f"Note '{name}' does not exist."

        content = note.read_text(
            encoding="utf-8"
        ).strip()

        if not content:

            return f"Note '{name}' is empty."

        return content

    def append_note(
        self,
        name: str,
        text: str,
    ) -> str:
        """
        Append text to a note.
        """

        name = name.strip()
        text = text.strip()

        if not name:

            return "Please provide a note name."

        if not text:

            return "Nothing to write."

        note = self.notes_dir / f"{name}.md"

        if not note.exists():

            return f"Note '{name}' does not exist."

        with note.open(
            "a",
            encoding="utf-8",
        ) as file:

            file.write(text + "\n")

        return f"Updated note '{name}'."

    def delete_note(
        self,
        name: str,
    ) -> str:
        """
        Delete a markdown note.
        """

        name = name.strip()

        if not name:

            return "Please provide a note name."

        note = self.notes_dir / f"{name}.md"

        if not note.exists():

            return f"Note '{name}' does not exist."

        note.unlink()

        return f"Deleted note '{name}'."

    def list_notes(
        self,
    ) -> str:
        """
        List every available note.
        """

        notes = sorted(
            self.notes_dir.glob("*.md")
        )

        if not notes:

            return "No notes found."

        names = [
            note.stem
            for note in notes
        ]

        return "\n".join(names)


notes_manager = NotesManager()