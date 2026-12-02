import pytest
from core.memory.embeddings import embedding_engine

def test_embedding_engine():
    v1 = embedding_engine.encode("favorite editor")
    v2 = embedding_engine.encode("IDE")
    assert len(v1) > 0
    assert len(v2) > 0