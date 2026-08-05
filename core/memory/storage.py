"""
Memory Storage

Handles reading and writing Markdown files.
"""

from pathlib import Path


MEMORY_ROOT = Path("memory")


class MemoryStorage:

    def __init__(self):

        self.root = MEMORY_ROOT

        self._create_directories()

    def _create_directories(self):

        folders = [
            "profile",
            "preferences",
            "projects",
            "knowledge",
            "daily",
            "archive",
        ]

        for folder in folders:

            (self.root / folder).mkdir(
                parents=True,
                exist_ok=True,
            )

    def write(
        self,
        category: str,
        filename: str,
        content: str,
    ):

        path = self.root / category / f"{filename}.md"

        # If the file doesn't exist, create it.
        if not path.exists():

            path.write_text(
                content,
                encoding="utf-8",
            )
            return

        existing = path.read_text(
            encoding="utf-8",
        )

        merged = self._merge_markdown(
            existing,
            content,
        )

        path.write_text(
            merged,
            encoding="utf-8",
        )

    def _merge_markdown(
        self,
        old: str,
        new: str,
    ) -> str:
        """
        Simple merge.

        If the content is identical, keep one copy.
        Otherwise append the new section.
        """

        if old.strip() == new.strip():
            return old

        return old.rstrip() + "\n\n---\n\n" + new.lstrip()

    def read(
        self,
        category: str,
        filename: str,
    ) -> str:

        path = self.root / category / f"{filename}.md"

        if not path.exists():

            return ""

        return path.read_text(
            encoding="utf-8",
        )

    def exists(
        self,
        category: str,
        filename: str,
    ) -> bool:

        return (
            self.root
            / category
            / f"{filename}.md"
        ).exists()


storage = MemoryStorage()