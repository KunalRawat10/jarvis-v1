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

    def handle(
        self,
        prompt: str,
    ) -> str | None:

        text = prompt.lower()

        if "open" not in text:

            return None

        for folder in self.folders:

            if folder in text:

                return self.open_folder(folder)

        return None


filesystem_manager = FilesystemManager()