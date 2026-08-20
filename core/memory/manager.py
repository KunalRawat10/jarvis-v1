"""
Memory Manager

Coordinates all memory operations.
"""

from pathlib import Path

from core.memory.extractor import extractor
from core.memory.storage import storage
from core.memory.vector_index import vector_index


class MemoryManager:



    def process_conversation(
        self,
        user_message: str,
        assistant_message: str,
    ):
        """
        Update long-term memory.
        """

        extracted = extractor.extract(user_message)

        for memory in extracted:

            storage.save_memory(
                memory["category"],
                memory["filename"],
                memory["field"],
                memory["value"],
            )

        if extracted:
            vector_index.invalidate()

    def _sanitize_filename(
        self,
        filename: str,
    ) -> str:
        """
        Remove path separators and extensions.
        """

        filename = Path(filename).name

        while "." in filename:
            filename = Path(filename).stem

        return filename.strip()

    def get_all_memory(self) -> str:
        """
        Return every stored memory as a single string.
        """

        memory_root = Path("memory")

        if not memory_root.exists():
            return ""

        memories = []

        for folder in sorted(memory_root.iterdir()):

            if not folder.is_dir():
                continue

            for file in sorted(folder.glob("*.md")):

                try:

                    content = file.read_text(
                        encoding="utf-8"
                    ).strip()

                    if content:
                        memories.append(content)

                except Exception:
                    continue

        return "\n\n".join(memories)


memory_manager = MemoryManager()