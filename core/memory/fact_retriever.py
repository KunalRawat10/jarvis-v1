"""
Fact Retriever

Retrieves the single most relevant
memory fact.
"""

from core.memory.vector_index import vector_index


class FactRetriever:

    def retrieve(
        self,
        question: str,
    ):

        results = vector_index.search(
            question,
            top_k=1,
        )

        if not results:
            return None

        score, fact = results[0]

        q_lower = question.lower()
        field_keywords = ["editor", "ide", "language", "birthday", "city", "location", "likes", "project", "hobbies", "hobby"]
        for key in field_keywords:
            if key in q_lower and key not in fact.get("field", "").lower():
                return None

        # Ignore weak matches
        if score < 0.35:
            return None

        return fact


fact_retriever = FactRetriever()