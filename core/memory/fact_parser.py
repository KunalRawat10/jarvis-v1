"""
Fact Parser

Extracts individual memory facts
from markdown memory files.
"""

from pathlib import Path


class FactParser:

    def parse_file(
        self,
        file: Path,
    ):

        text = file.read_text(
            encoding="utf-8"
        )

        lines = text.splitlines()

        category = file.parent.name

        facts = []

        current_field = None

        for line in lines:

            line = line.strip()

            if not line:

                continue

            if line.startswith("# "):

                continue

            if line.startswith("## "):

                current_field = line[3:].strip()

                continue

            if current_field:

                facts.append(

                    {
                        "category": category,
                        "source": file.stem,
                        "field": current_field,
                        "value": line,
                    }

                )

                current_field = None

        return facts

    def parse_memory(self):

        from core.memory.storage import storage
        memory_root = storage.root

        all_facts = []

        for file in memory_root.rglob("*.md"):

            all_facts.extend(

                self.parse_file(file)

            )

        return all_facts


fact_parser = FactParser()