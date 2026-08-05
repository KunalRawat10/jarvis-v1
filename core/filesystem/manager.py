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

        return None


filesystem_manager = FilesystemManager()