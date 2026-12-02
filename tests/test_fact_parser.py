import pytest
from core.memory.fact_parser import fact_parser

def test_fact_parser():
    facts = fact_parser.parse_memory()
    assert isinstance(facts, list)