import pytest
from core.memory.vector_index import vector_index

def test_vector_index_search():
    vector_index.build()
    results = vector_index.search("When is my birthday?")
    assert isinstance(results, list)