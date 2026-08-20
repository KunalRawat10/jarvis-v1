"""
Filesystem Manager

Performs filesystem operations
for the Filesystem Skill.
"""

import os
from pathlib import Path


class FilesystemManager:

    def __init__(self):

        home = Path.home()

        self.folders = {

            "desktop": [

                home / "Desktop",
                home / "Desktop" / "Notes",

                home / "OneDrive" / "Desktop",
                home / "OneDrive" / "Desktop" / "Notes",

            ],

            "downloads": [

                home / "Downloads",

            ],

            "documents": [

                home / "Documents",

                home / "OneDrive" / "Documents",

            ],

            "pictures": [

                home / "Pictures",

                home / "OneDrive" / "Pictures",

            ],

        }

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------

    def _get_folder(
        self,
        name: str,
    ) -> Path | None:

        for path in self.folders.get(name, []):

            if path.exists():

                return path

        return None

    def _find_in_folders(
        self,
        name: str,
    ) -> Path | None:

        import re

        target_norm = re.sub(r"\s+\.", ".", name.lower().strip())
        target_stem = re.sub(r"\.(?:text|txt|md|pdf|docx|py|json)$", "", target_norm, flags=re.IGNORECASE).strip()

        all_search_bases = []
        for folder_paths in self.folders.values():
            all_search_bases.extend(folder_paths)

        try:
            from core.notes.manager import notes_manager
            if notes_manager.notes_dir and notes_manager.notes_dir not in all_search_bases:
                all_search_bases.append(notes_manager.notes_dir)
        except Exception:
            pass

        for base in all_search_bases:

            if not base.exists():

                continue

            candidate = base / name

            if candidate.exists():
                return candidate

            try:
                for item in base.iterdir():
                    item_norm = re.sub(r"\s+\.", ".", item.name.lower().strip())
                    if item_norm == target_norm or item.stem.lower() == target_stem:
                        return item
            except OSError:
                continue

        return None

    # -------------------------------------------------
    # Open
    # -------------------------------------------------

    def open_folder(
        self,
        name: str,
    ) -> str | None:

        folder = self._get_folder(name)

        if folder is None:

            return f"{name.title()} folder not found."

        os.startfile(folder)

        return f"Opening {name.title()}."

    def open_file(
        self,
        name: str,
    ) -> str:

        path = self._find_in_folders(name)

        if path is None:

            return f"Could not find '{name}'."

        try:

            os.startfile(path)

            from core.logger import logger

            logger.info(f"Opening file {path}")

            return f"Opening {name}."

        except OSError as error:

            return f"Could not open '{name}': {error}"

    # -------------------------------------------------
    # Create Folder
    # -------------------------------------------------

    def create_folder(
        self,
        name: str,
    ) -> str:

        desktop = self._get_folder("desktop")

        if desktop is None:

            return "Desktop folder not found."

        folder = desktop / name

        if folder.exists():

            return f"Folder '{name}' already exists."

        folder.mkdir()

        return f"Created folder '{name}'."

    # -------------------------------------------------
    # Create File
    # -------------------------------------------------

    def create_file(
        self,
        name: str,
    ) -> str:

        desktop = self._get_folder("desktop")

        if desktop is None:

            return "Desktop folder not found."

        file = desktop / name

        if file.exists():

            return f"File '{name}' already exists."

        file.touch()

        return f"Created file '{name}'."

    # -------------------------------------------------
    # Rename
    # -------------------------------------------------

    def rename(
        self,
        old_name: str,
        new_name: str,
    ) -> str:

        source = self._find_in_folders(
            old_name
        )

        if source is None:

            return (
                f"Could not find "
                f"'{old_name}'."
            )

        destination = (
            source.parent / new_name
        )

        if destination.exists():

            return (
                f"'{new_name}' "
                f"already exists."
            )

        try:

            source.rename(destination)

        except OSError as error:

            return (
                f"Could not rename "
                f"'{old_name}' "
                f"to '{new_name}': "
                f"{error}"
            )

        kind = (
            "folder"
            if source.is_dir()
            else "file"
        )

        return (
            f"Renamed {kind} "
            f"'{old_name}' "
            f"to '{new_name}'."
        )
            # -------------------------------------------------
    # Rename Parser
    # -------------------------------------------------

    def _parse_rename(
        self,
        prompt: str,
    ) -> tuple[str, str] | None:
        """
        Parse rename commands.

        Supports:

        rename old.txt to new.txt
        rename old.txt 2 new.txt
        rename old.txt do new.txt
        rename old.txt2new.txt
        re-name old.txt to new.txt
        re name old.txt to new.txt
        """

        import re

        prompt = prompt.strip()

        # ---------------------------------
        # Standard:
        # rename hello.txt to app.txt
        # rename hello.txt 2 app.txt
        # rename hello.txt do app.txt
        # ---------------------------------

        match = re.search(
            r"(?:re-?name|re\s+name|rename)\s+(.+?)\s+(?:to|2|do)\s+(.+)",
            prompt,
            re.IGNORECASE,
        )

        if match:
            return (
                match.group(1).strip(),
                match.group(2).strip(),
            )

        # ---------------------------------
        # Whisper sometimes produces:
        #
        # rename hello.txt2app.txt
        # ---------------------------------

        match = re.search(
            r"(?:re-?name|re\s+name|rename)\s+(.+?\.[a-zA-Z0-9]+)2(.+\.[a-zA-Z0-9]+)",
            prompt,
            re.IGNORECASE,
        )

        if match:
            return (
                match.group(1).strip(),
                match.group(2).strip(),
            )

        return None

    # -------------------------------------------------
    # Command Router
    # -------------------------------------------------

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        # ---------------------------------
        # Open Folder or File
        # ---------------------------------

        if text.startswith("open "):

            target = prompt[5:].strip()

            if target:

                for folder in self.folders:

                    if folder in target.lower():

                        return self.open_folder(folder)

                return self.open_file(target)

        # ---------------------------------
        # Create Folder
        # ---------------------------------

        if text.startswith("create folder"):

            name = prompt[len("create folder"):].strip()

            if not name:

                return "What should I name the folder?"

            return self.create_folder(name)

        # ---------------------------------
        # Create File
        # ---------------------------------

        if text.startswith("create file"):

            name = prompt[len("create file"):].strip()

            if not name:

                return "What should I name the file?"

            return self.create_file(name)

        # ---------------------------------
        # Rename
        # ---------------------------------

        if "rename" in text or "re-name" in text or "re name" in text:

            parsed = self._parse_rename(
                prompt
            )

            if parsed is None:

                return (
                    "Usage: rename <old> to <new>"
                )

            old_name, new_name = parsed

            return self.rename(

                old_name,

                new_name,

            )

        return None


filesystem_manager = FilesystemManager()