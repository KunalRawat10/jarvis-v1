"""
Memory Manager

Coordinates all memory operations.
"""

from pathlib import Path

from core.memory.decision import decision_engine
from core.memory.retriever import retriever
from core.memory.storage import storage


class MemoryManager:

    def retrieve_context(self, user_prompt: str) -> str:
        """
        Return memories relevant to the current prompt.
        """
        return retriever.retrieve(user_prompt)

    def process_conversation(
        self,
        user_message: str,
        assistant_message: str,
    ):
        """
        Analyze the latest conversation and
        update long-term memory if needed.
        """

        decision = decision_engine.decide(user_message)

        action = decision.get("action")

        if action == "IGNORE":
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

        # Clean filename returned by the AI
        filename = self._sanitize_filename(filename)

        markdown = self._dict_to_markdown(
            category,
            content,
        )

        storage.write(
            category,
            filename,
            markdown,
        )

    def _sanitize_filename(
        self,
        filename: str,
    ) -> str:
        """
        Convert AI-generated filenames into safe filenames.

        Examples:
            projects/jarvis.json -> jarvis
            user.md -> user
            profile\\user -> user
        """

        filename = Path(filename).name

        while "." in filename:
            filename = Path(filename).stem

        return filename.strip()

    def _dict_to_markdown(
        self,
        title: str,
        data: dict,
    ) -> str:

        lines = [
            f"# {title.title()}",
            "",
        ]

        for key, value in data.items():

            lines.append(
                f"## {key.replace('_', ' ').title()}"
            )

            lines.append(str(value))

            lines.append("")

        return "\n".join(lines)


memory_manager = MemoryManager()