"""
Memory Manager

Coordinates all memory operations.
"""

from pathlib import Path

from core.memory.decision import decision_engine
from core.memory.extractor import extractor
from core.memory.retriever import retriever
from core.memory.storage import storage


class MemoryManager:

    def retrieve_context(self, user_prompt: str) -> str:
        """
        Return relevant memories.
        """

        memories = retriever.retrieve(user_prompt)

        if not memories:
            return ""

        return (
            "Relevant Long-Term Memory:\n"
            "--------------------------\n\n"
            f"{memories}"
        )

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

        decision = decision_engine.decide(
            user_message
        )

        if decision.get("action") == "IGNORE":
            return

        category = decision.get("category")
        filename = decision.get("filename")
        content = decision.get("content")

        if not (
            category
            and filename
            and content
        ):
            return

        filename = self._sanitize_filename(
            filename
        )

        for field, value in content.items():

            storage.save_memory(
                category,
                filename,
                field,
                value,
            )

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