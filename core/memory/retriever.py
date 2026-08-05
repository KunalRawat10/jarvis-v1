"""
Memory Retriever

Retrieves only the memories relevant to the user's prompt.
"""

from pathlib import Path

MEMORY_ROOT = Path("memory")


class MemoryRetriever:

    def retrieve(self, user_prompt: str) -> str:
        """
        Search the memory folder and return only
        the relevant memories.
        """

        prompt = user_prompt.lower()

        memories = []

        category_keywords = {
            "profile": [
                "name",
                "age",
                "who am i",
                "birthday",
                "live",
            ],

            "preferences": [
                "favorite",
                "prefer",
                "like",
                "editor",
                "language",
                "food",
                "music",
            ],

            "projects": [
                "project",
                "jarvis",
                "build",
                "working",
                "develop",
                "code",
            ],

            "knowledge": [
                "remember",
                "know",
                "knowledge",
            ],

            "daily": [
                "today",
                "yesterday",
                "meeting",
                "task",
            ],
        }

        selected_categories = set()

        for category, keywords in category_keywords.items():

            if any(word in prompt for word in keywords):
                selected_categories.add(category)

        # If nothing matches, don't waste tokens
        if not selected_categories:
            return ""

        for category in selected_categories:

            folder = MEMORY_ROOT / category

            if not folder.exists():
                continue

            for file in folder.glob("*.md"):

                try:
                    content = file.read_text(encoding="utf-8")

                    filename = file.stem.replace("_", " ").lower()

                    # Score relevance
                    score = 0

                    if filename in prompt:
                        score += 5

                    for word in prompt.split():

                        if len(word) < 3:
                            continue

                        if word in content.lower():
                            score += 1

                    if score > 0:
                        memories.append((score, content))

                except Exception:
                    continue

        if not memories:
            return ""

        memories.sort(
            key=lambda x: x[0],
            reverse=True,
        )

        top_memories = memories[:5]

        context = "Relevant Memory:\n\n"

        for _, memory in top_memories:

            context += memory
            context += "\n\n"

        return context.strip()


retriever = MemoryRetriever()