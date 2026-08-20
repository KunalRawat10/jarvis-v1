"""
Fact Vector Index

Indexes every individual memory fact.
"""

import threading

import numpy as np

from core.memory.embeddings import embedding_engine
from core.memory.fact_parser import fact_parser


class VectorIndex:

    def __init__(self):

        self.entries = []
        self._dirty = False
        self._lock = threading.Lock()

    def invalidate(self):
        """
        Mark the vector index as stale following a memory write.
        """
        with self._lock:
            self._dirty = True

    def build(self):

        with self._lock:

            facts = fact_parser.parse_memory()

            seen = set()

            new_entries = []

            for fact in facts:

                key = (

                    fact["category"].lower(),

                    fact["field"].lower(),

                    fact["value"].lower(),

                )

                if key in seen:
                    continue

                seen.add(key)

                source = fact.get("source", "")

                if source and source.lower() != fact["category"].lower():

                    context_prefix = f"{fact['category']} {source}"

                else:

                    context_prefix = fact["category"]

                text = f"{context_prefix} {fact['field']}: {fact['value']}"

                vector = embedding_engine.encode(text)

                new_entries.append(

                    {

                        "category": fact["category"],

                        "field": fact["field"],

                        "value": fact["value"],

                        "vector": vector,

                    }

                )

            self.entries = new_entries
            self._dirty = False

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
        # Build the index if uninitialized
        # or if marked dirty by a write.
        # -----------------------------
        if not self.entries or self._dirty:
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