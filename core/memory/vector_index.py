"""
Fact Vector Index

Indexes every individual memory fact.
"""

import numpy as np

from core.memory.embeddings import embedding_engine
from core.memory.fact_parser import fact_parser


class VectorIndex:

    def __init__(self):

        self.entries = []

    def build(self):

        self.entries.clear()

        facts = fact_parser.parse_memory()

        seen = set()

        for fact in facts:

            key = (

                fact["category"].lower(),

                fact["field"].lower(),

                fact["value"].lower(),

            )

            if key in seen:
                continue

            seen.add(key)

            text = f"{fact['field']}: {fact['value']}"

            vector = embedding_engine.encode(text)

            self.entries.append(

                {

                    "category": fact["category"],

                    "field": fact["field"],

                    "value": fact["value"],

                    "vector": vector,

                }

            )

        print(
            f"Indexed {len(self.entries)} unique facts."
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.20,
    ):

        # -----------------------------
        # Build the index only once,
        # when it is first needed.
        # -----------------------------
        if not self.entries:
            self.build()

        query_vector = embedding_engine.encode(query)

        scored = []

        for fact in self.entries:

            similarity = float(

                np.dot(
                    query_vector,
                    fact["vector"],
                )

            )

            if similarity < threshold:
                continue

            result = {

                "category": fact["category"],

                "field": fact["field"],

                "value": fact["value"],

            }

            scored.append(

                (

                    similarity,

                    result,

                )

            )

        scored.sort(

            key=lambda x: x[0],

            reverse=True,

        )

        return scored[:top_k]


vector_index = VectorIndex()