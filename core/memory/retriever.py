"""
Memory Retriever

Finds memories relevant to the current user prompt.
"""

from pathlib import Path

MEMORY_ROOT = Path("memory")


class MemoryRetriever:

    def retrieve(self, user_prompt: str) -> str:
        """
        Search all memory files and return only
        memories related to the user's prompt.
        """

        prompt = user_prompt.lower()

        matches = []

        for category in MEMORY_ROOT.iterdir():

            if not category.is_dir():
                continue

            for file in category.glob("*.md"):

                text = file.read_text(
                    encoding="utf-8"
                )

                if self._is_relevant(
                    prompt,
                    text.lower(),
                    file.stem.lower(),
                ):
                    matches.append(text)

        return "\n\n".join(matches)

    def _is_relevant(
        self,
        prompt: str,
        memory: str,
        filename: str,
    ) -> bool:
        """
        Very simple keyword matcher.
        Later we'll replace this with embeddings.
        """

        words = prompt.split()

        for word in words:

            if len(word) < 3:
                continue

            if word in memory:
                return True

            if word in filename:
                return True

        return False


retriever = MemoryRetriever()