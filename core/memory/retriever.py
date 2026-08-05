"""
Hybrid Memory Retriever

Combines semantic vector search
and keyword matching.
"""

import re

from core.memory.vector_index import vector_index


class MemoryRetriever:

    def retrieve(
        self,
        prompt: str,
    ) -> str:

        prompt = prompt.lower()

        keywords = {

            word

            for word in re.findall(
                r"[a-zA-Z]+",
                prompt,
            )

            if len(word) > 2

        }

        semantic_results = vector_index.search(
            prompt,
            top_k=10,
        )

        combined = []

        for semantic_score, entry in semantic_results:

            text = entry["text"]

            lower = text.lower()

            keyword_score = 0

            # ------------------------
            # Keyword Match
            # ------------------------

            for word in keywords:

                if word in lower:

                    keyword_score += 2

            # ------------------------
            # Heading Match
            # ------------------------

            for line in lower.splitlines():

                if line.startswith("##"):

                    for word in keywords:

                        if word in line:

                            keyword_score += 5

            # ------------------------
            # Filename Match
            # ------------------------

            filename = entry["path"].lower()

            for word in keywords:

                if word in filename:

                    keyword_score += 8

            final_score = (

                keyword_score

                +

                semantic_score * 10

            )

            combined.append(

                (

                    final_score,

                    text,

                )

            )

        combined.sort(

            reverse=True,

            key=lambda x: x[0],

        )

        return "\n\n".join(

            text

            for _, text in combined[:3]

        )


retriever = MemoryRetriever()