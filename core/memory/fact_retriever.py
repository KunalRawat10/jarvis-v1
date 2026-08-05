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

        # Ignore weak matches
        if score < 0.25:
            return None

        return fact


fact_retriever = FactRetriever()