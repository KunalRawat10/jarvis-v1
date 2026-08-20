"""
Memory Storage

Stores structured memories as JSON and exports
clean Markdown for retrieval and inspection.
"""

import json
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

    def save_memory(
        self,
        category: str,
        filename: str,
        field: str,
        value,
    ):
        """
        Save or update one structured memory.
        """

        json_path = (
            self.root
            / category
            / f"{filename}.json"
        )
        json_path.parent.mkdir(parents=True, exist_ok=True)

        if json_path.exists():

            data = json.loads(
                json_path.read_text(
                    encoding="utf-8"
                )
            )

        else:

            data = {}

        data[field] = value

        json_path.write_text(
            json.dumps(
                data,
                indent=4,
            ),
            encoding="utf-8",
        )

        self._export_markdown(
            category,
            filename,
            data,
        )

    def _export_markdown(
        self,
        category,
        filename,
        data,
    ):

        md_path = (
            self.root
            / category
            / f"{filename}.md"
        )

        lines = [
            f"# {category.title()}",
            "",
        ]

        for key, value in data.items():

            heading = (
                key.replace("_", " ")
                .title()
            )

            lines.append(
                f"## {heading}"
            )

            lines.append(str(value))

            lines.append("")

        md_path.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )

    def read(
        self,
        category,
        filename,
    ):

        md_path = (
            self.root
            / category
            / f"{filename}.md"
        )

        if not md_path.exists():
            return ""

        return md_path.read_text(
            encoding="utf-8"
        )


storage = MemoryStorage()