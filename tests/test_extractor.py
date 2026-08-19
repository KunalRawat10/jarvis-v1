import pytest
from core.memory.extractor import extractor

def test_fact_extractor():
    res = extractor.extract("My favorite editor is VS Code")
    assert isinstance(res, list)