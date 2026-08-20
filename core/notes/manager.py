"""
Notes Manager

Performs note operations for the Notes Skill,
supporting desktop-visible note storage, active note session context,
and OS-level note opening.
"""

import os
import re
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

    def _clean_note_name(self, name: str) -> str:
        """
        Clean and normalize raw note name.
        Handles extensions (.text, .txt, .md), STT punctuation, and whitespace.
        """
        if not name:
            return ""
        clean = name.strip().strip("'\"")
        # Remove trailing periods, commas, question marks
        clean = clean.rstrip(".?!,")
        # Strip explicit extension if provided
        clean = re.sub(r"\.(?:md|txt|text)$", "", clean, flags=re.IGNORECASE).strip()
        # Remove commas inside filename transcribed like "test, read"
        clean = re.sub(r"[,]+", " ", clean)
        # Normalize whitespace
        clean = " ".join(clean.split())
        return clean

    def _find_note_file(self, name: str) -> Optional[Path]:
        """
        Find a note file by name (exact, stem, extensionless, case-insensitive, space-collapsed).
        """
        clean_name = self._clean_note_name(name)
        if not clean_name:
            return None

        # 1. Exact matches
        for ext in [".md", ".txt"]:
            p = self.notes_dir / f"{clean_name}{ext}"
            if p.exists():
                return p

        # 2. Case-insensitive / stem matches
        clean_lower = clean_name.lower()
        clean_no_space = clean_lower.replace(" ", "")

        candidates = []
        if self.notes_dir.exists():
            for f in self.notes_dir.iterdir():
                if not f.is_file():
                    continue
                stem_lower = f.stem.lower()
                stem_no_space = stem_lower.replace(" ", "")
                if stem_lower == clean_lower or stem_no_space == clean_no_space:
                    return f
                candidates.append(f)

        # 3. Substring / partial match fallback
        for f in candidates:
            if clean_lower in f.stem.lower() or f.stem.lower() in clean_lower:
                return f

        return None

    def create_note(self, name: str) -> str:
        """Create a new markdown note."""
        clean_name = self._clean_note_name(name)
        if not clean_name:
            clean_name = "note"

        self.notes_dir.mkdir(parents=True, exist_ok=True)
        note = self.notes_dir / f"{clean_name}.md"

        if note.exists():
            self.active_note = clean_name
            logger.info(f"Note '{clean_name}' already exists at {note.resolve()}")
            return f"Note '{clean_name}' already exists."

        note.touch()
        self.active_note = clean_name
        logger.info(f"Created note '{clean_name}' at {note.resolve()}")
        return f"Created note '{clean_name}'."

    def read_note(self, name: str) -> str:
        """Read a markdown note."""
        clean_name = self._clean_note_name(name)
        if not clean_name or clean_name.lower() in ("the note", "my note", "active note", "the active note", "it", "that"):
            if self.active_note:
                clean_name = self.active_note
            else:
                existing = sorted(self.notes_dir.glob("*.md"), key=os.path.getmtime, reverse=True)
                if existing:
                    clean_name = existing[0].stem
                else:
                    return "No notes found to read."

        note = self._find_note_file(clean_name)
        if not note or not note.exists():
            return f"Note '{clean_name}' does not exist."

        self.active_note = note.stem
        content = note.read_text(encoding="utf-8").strip()
        if not content:
            return f"Note '{note.stem}' is empty."

        return content

    def open_note(self, name: str) -> str:
        """Open a markdown note in the default OS application."""
        clean_name = self._clean_note_name(name)
        if not clean_name or clean_name.lower() in ("the note", "my note", "active note", "the active note", "it", "that"):
            if self.active_note:
                clean_name = self.active_note
            else:
                existing = sorted(self.notes_dir.glob("*.md"), key=os.path.getmtime, reverse=True)
                if existing:
                    clean_name = existing[0].stem
                else:
                    return "No notes found to open."

        note = self._find_note_file(clean_name)
        if not note or not note.exists():
            return f"Note '{clean_name}' does not exist."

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
            logger.exception(f"Failed to open note '{clean_name}': {e}")
            return f"Opening {note.stem} note."

    def append_note(self, name: str, text: str) -> str:
        """Append text to a note."""
        clean_name = self._clean_note_name(name)
        text = text.strip()

        if not clean_name or clean_name.lower() in ("the note", "my note", "active note", "the active note", "it", "that"):
            if self.active_note:
                clean_name = self.active_note
            else:
                clean_name = "note"

        if not text:
            return "Nothing to write."

        note = self._find_note_file(clean_name)
        if not note or not note.exists():
            self.notes_dir.mkdir(parents=True, exist_ok=True)
            note = self.notes_dir / f"{clean_name}.md"
            note.touch()

        with note.open("a", encoding="utf-8") as file:
            file.write(text + "\n")

        self.active_note = note.stem
        logger.info(f"Appended text to note '{note.stem}' at {note.resolve()}")
        return f"Updated note '{note.stem}'."

    def delete_note(self, name: str) -> str:
        """Delete a markdown note."""
        clean_name = self._clean_note_name(name)
        if not clean_name:
            if self.active_note:
                clean_name = self.active_note
            else:
                return "Please provide a note name."

        note = self._find_note_file(clean_name)
        if not note or not note.exists():
            return f"Note '{clean_name}' does not exist."

        note.unlink()
        if self.active_note and self.active_note.lower() == clean_name.lower():
            self.active_note = None

        logger.info(f"Deleted note '{note.stem}'")
        return f"Deleted note '{note.stem}'."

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