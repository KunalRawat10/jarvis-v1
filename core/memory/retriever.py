"""
Memory Retriever

Retrieves only memories that are relevant
to the current user prompt.
"""

from pathlib import Path

from core.memory.storage import MEMORY_ROOT


class MemoryRetriever:

    def retrieve(
        self,
        prompt: str,
    ) -> str:

        prompt = prompt.lower()

        memories = []

        keywords = set(prompt.split())

        for file in MEMORY_ROOT.rglob("*.md"):

            try:

                text = file.read_text(
                    encoding="utf-8"
                )

            except Exception:
                continue

            score = 0

            lower = text.lower()

            for word in keywords:

                if len(word) < 3:
                    continue

                if word in lower:
                    score += 1

            if score > 0:

                memories.append(
                    (
                        score,
                        file,
                        text,
                    )
                )

        memories.sort(
            key=lambda x: x[0],
            reverse=True,
        )

        top = memories[:5]

        return "\n\n".join(
            memory[2]
            for memory in top
        )


retriever = MemoryRetriever()