import pytest
from core.memory.fact_formatter import fact_formatter

def test_fact_formatter():
    fact = {"field": "editor", "value": "VS Code"}
    res = fact_formatter.format(fact)
    assert "VS Code" in res