"""
Context Retriever

Builds semantic memory context
for AI conversations.
"""

from core.memory.vector_index import vector_index


class ContextRetriever:

    def __init__(self):

        self.memory_keywords = {

            "my",
            "me",
            "mine",
            "birthday",
            "editor",
            "ide",
            "language",
            "project",
            "projects",
            "learning",
            "learn",
            "like",
            "likes",
            "favorite",
            "preferences",
            "preference",

        }

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> str:

        text = query.lower()

        # Don't perform semantic memory search
        # unless the prompt is likely about memory.
        if not any(
            keyword in text
            for keyword in self.memory_keywords
        ):
            return ""

        results = vector_index.search(
            query,
            top_k=top_k,
            threshold=0.20,
        )

        if not results:
            return ""

        lines = []

        for _, fact in results:

            lines.append(
                f"- {fact['field']}: {fact['value']}"
            )

        return "\n".join(lines)


context_retriever = ContextRetriever()