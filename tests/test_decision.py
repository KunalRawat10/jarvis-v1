import pytest
from core.memory.decision import decision_engine

def test_decision_engine():
    res = decision_engine.decide("My name is Kunal.")
    assert isinstance(res, dict)