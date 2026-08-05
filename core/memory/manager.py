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

        # ----------------------------------------
        # Rule-based extraction
        # ----------------------------------------

        extracted = extractor.extract(user_message)

        for memory in extracted:

            storage.save_memory(
                memory["category"],
                memory["filename"],
                memory["field"],
                memory["value"],
            )

        # ----------------------------------------
        # AI-based extraction
        # ----------------------------------------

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

        filename = Path(filename).name

        while "." in filename:
            filename = Path(filename).stem

        return filename.strip()


memory_manager = MemoryManager()