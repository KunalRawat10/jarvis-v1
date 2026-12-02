"""
Embedding Engine

Generates sentence embeddings
for semantic memory search.
"""

import threading


class EmbeddingEngine:

    def __init__(self):

        self.model = None

        self._lock = threading.Lock()

    def _load_model(self):

        if self.model is None:

            with self._lock:

                if self.model is None:

                    print("Loading embedding model...")

                    from sentence_transformers import SentenceTransformer

                    self.model = SentenceTransformer(
                        "all-MiniLM-L6-v2"
                    )

                    print("Embedding model ready.")

    def encode(
        self,
        text: str,
    ):

        self._load_model()

        return self.model.encode(
            text,
            normalize_embeddings=True,
        )


embedding_engine = EmbeddingEngine()