import pytest
from core.memory.fact_retriever import fact_retriever

def test_fact_retriever():
    fact = fact_retriever.retrieve("When is my birthday?")
    assert fact is None or isinstance(fact, dict)