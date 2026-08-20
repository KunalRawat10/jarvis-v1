"""
Notes Manager

Performs note operations for the Notes Skill,
supporting desktop-visible note storage, active note session context,
and OS-level note opening.
"""

import os
import sys
from pathlib import Path
from typing import Optional

from core.logger import logger


class NotesManager:
    """
    Handles all note filesystem operations and session context.
    """

    def __init__(self):
        self.notes_dir = self._resolve_notes_dir()
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.active_note: Optional[str] = None

    def _resolve_notes_dir(self) -> Path:
        """
        Resolve the user-visible notes directory.
        Priority:
        1. Explicit NOTES_DIR environment variable
        2. User Desktop/Notes folder
        3. Local notes/ fallback
        """
        env_notes = os.getenv("NOTES_DIR")
        if env_notes and env_notes.strip():
            return Path(env_notes.strip())

        home = Path.home()
        desktop_candidates = [
            home / "Desktop",
            home / "OneDrive" / "Desktop",
        ]
        for desktop in desktop_candidates:
            if desktop.exists() and desktop.is_dir():
                return desktop / "Notes"

        return Path("notes")

    def _find_note_file(self, name: str) -> Optional[Path]:
        """Find a note file by name (case-insensitive fallback)."""
        clean_name = name.strip()
        exact = self.notes_dir / f"{clean_name}.md"
        if exact.exists():
            return exact

        # Case-insensitive match
        name_lower = clean_name.lower()
        for f in self.notes_dir.glob("*.md"):
            if f.stem.lower() == name_lower:
                return f
        return None

    def create_note(self, name: str) -> str:
        """Create a new markdown note."""
        name = name.strip().rstrip(".").strip("'\"")
        if not name:
            return "Please provide a note name."

        self.notes_dir.mkdir(parents=True, exist_ok=True)
        note = self.notes_dir / f"{name}.md"

        if note.exists():
            self.active_note = name
            return f"Note '{name}' already exists."

        note.touch()
        self.active_note = name
        logger.info(f"Created note '{name}' at {note.resolve()}")
        return f"Created note '{name}'."

    def read_note(self, name: str) -> str:
        """Read a markdown note."""
        name = name.strip().rstrip(".").strip("'\"")
        if not name:
            return "Please provide a note name."

        note = self._find_note_file(name)
        if not note or not note.exists():
            return f"Note '{name}' does not exist."

        self.active_note = note.stem
        content = note.read_text(encoding="utf-8").strip()
        if not content:
            return f"Note '{name}' is empty."

        return content

    def open_note(self, name: str) -> str:
        """Open a markdown note in the default OS application."""
        name = name.strip().rstrip(".").strip("'\"")
        if not name:
            return "Please provide a note name."

        note = self._find_note_file(name)
        if not note or not note.exists():
            return f"Note '{name}' does not exist."

        self.active_note = note.stem
        logger.info(f"Opening note '{note.stem}' at {note.resolve()}")

        try:
            if sys.platform == "win32":
                os.startfile(str(note.resolve()))
            elif sys.platform == "darwin":
                import subprocess
                subprocess.Popen(["open", str(note.resolve())])
            else:
                import subprocess
                subprocess.Popen(["xdg-open", str(note.resolve())])
            return f"Opening {note.stem} note."
        except Exception as e:
            logger.exception(f"Failed to open note '{name}': {e}")
            return f"Opening {note.stem} note."

    def append_note(self, name: str, text: str) -> str:
        """Append text to a note."""
        name = name.strip().rstrip(".").strip("'\"")
        text = text.strip()

        if not name:
            return "Please provide a note name."
        if not text:
            return "Nothing to write."

        note = self._find_note_file(name)
        if not note or not note.exists():
            # If note does not exist, create it and append
            note = self.notes_dir / f"{name}.md"
            note.touch()

        with note.open("a", encoding="utf-8") as file:
            file.write(text + "\n")

        self.active_note = note.stem
        logger.info(f"Appended text to note '{note.stem}'")
        return f"Updated note '{note.stem}'."

    def delete_note(self, name: str) -> str:
        """Delete a markdown note."""
        name = name.strip().rstrip(".").strip("'\"")
        if not name:
            return "Please provide a note name."

        note = self._find_note_file(name)
        if not note or not note.exists():
            return f"Note '{name}' does not exist."

        note.unlink()
        if self.active_note and self.active_note.lower() == name.lower():
            self.active_note = None

        logger.info(f"Deleted note '{name}'")
        return f"Deleted note '{name}'."

    def list_notes(self) -> str:
        """List every available note."""
        if not self.notes_dir.exists():
            return "No notes found."

        notes = sorted(self.notes_dir.glob("*.md"))
        if not notes:
            return "No notes found."

        names = [note.stem for note in notes]
        return "\n".join(names)

    def get_active_note(self) -> Optional[str]:
        """Return the current session active note name."""
        return self.active_note

    def reset_active_note(self):
        """Reset the current session active note."""
        self.active_note = None


notes_manager = NotesManager()