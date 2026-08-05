"""
Filesystem Manager

Performs filesystem operations
for the Filesystem Skill.
"""

import os
import re
from pathlib import Path


class FilesystemManager:

    def __init__(self):

        home = Path.home()

        self.folders = {

            "desktop": [

                home / "Desktop",

                home / "OneDrive" / "Desktop",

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

    def open_folder(
        self,
        name: str,
    ) -> str | None:

        name = name.lower()

        if name not in self.folders:

            return None

        for path in self.folders[name]:

            if path.exists():

                os.startfile(path)

                return f"Opening {name.title()}."

        return f"{name.title()} folder not found."

    def create_folder(
        self,
        name: str,
    ) -> str:

        desktop = None

        for path in self.folders["desktop"]:

            if path.exists():

                desktop = path

                break

        if desktop is None:

            return "Desktop folder not found."

        folder = desktop / name

        if folder.exists():

            return f"Folder '{name}' already exists."

        folder.mkdir()

        return f"Created folder '{name}'."

    def create_file(
        self,
        name: str,
    ) -> str:

        desktop = None

        for path in self.folders["desktop"]:

            if path.exists():

                desktop = path

                break

        if desktop is None:

            return "Desktop folder not found."

        file = desktop / name

        if file.exists():

            return f"File '{name}' already exists."

        file.touch()

        return f"Created file '{name}'."

    def _find_in_folders(
        self,
        name: str,
    ) -> Path | None:

        for folder_paths in self.folders.values():

            for base in folder_paths:

                if not base.exists():

                    continue

                candidate = base / name

                if candidate.exists():

                    return candidate

        return None

    def rename(
        self,
        old_name: str,
        new_name: str,
    ) -> str:

        print(f"[rename debug] old_name: {old_name}")
        print(f"[rename debug] new_name: {new_name}")

        source = self._find_in_folders(old_name)

        if source is None:

            print("[rename debug] source found: False")
            print(
                f"[rename debug] return: "
                f"Could not find '{old_name}'."
            )

            return f"Could not find '{old_name}'."

        print("[rename debug] source found: True")
        print(f"[rename debug] source path: {source}")

        destination = source.parent / new_name

        print(f"[rename debug] destination path: {destination}")

        if destination.exists():

            print(
                f"[rename debug] return: "
                f"'{new_name}' already exists."
            )

            return f"'{new_name}' already exists."

        is_folder = source.is_dir()

        try:

            source.rename(destination)

        except OSError as error:

            print(
                f"[rename debug] return: "
                f"Could not rename '{old_name}' "
                f"to '{new_name}': {error}"
            )

            return (
                f"Could not rename '{old_name}' "
                f"to '{new_name}': {error}"
            )

        kind = "folder" if is_folder else "file"

        print(
            f"[rename debug] return: "
            f"Renamed {kind} '{old_name}' to '{new_name}'."
        )

        return f"Renamed {kind} '{old_name}' to '{new_name}'."

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        # -------------------------
        # Open folders
        # -------------------------

        if "open" in text:

            for folder in self.folders:

                if folder in text:

                    return self.open_folder(folder)

        # -------------------------
        # Create folder
        # -------------------------

        if text.startswith("create folder"):

            name = prompt[len("create folder"):].strip()

            if not name:

                return "What should I name the folder?"

            return self.create_folder(name)

        # -------------------------
        # Create file
        # -------------------------

        if text.startswith("create file"):

            name = prompt[len("create file"):].strip()

            if not name:

                return "What should I name the file?"

            return self.create_file(name)

        # -------------------------
        # Rename file or folder
        # -------------------------

        if "rename" in text:

            print("PROMPT:", prompt)

            match = re.search(
                r"rename\s+(.+?)\s+(?:to|2)\s+(.+)",
                prompt,
                re.IGNORECASE,
            )

            print("MATCH:", match)

            if not match:

                return (
                    "Usage: rename <name> to <new name>"
                )

            old_name = match.group(1).strip()
            new_name = match.group(2).strip()

            if not old_name or not new_name:

                return (
                    "Usage: rename <name> to <new name>"
                )

            raise Exception("RENAME FUNCTION IS ABOUT TO BE CALLED")

        return None


filesystem_manager = FilesystemManager()