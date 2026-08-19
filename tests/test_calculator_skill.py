import pytest
from core.skills.calculator import calculator_skill

def test_calculator_skill_examples():
    assert calculator_skill.handle("12 + 8") == "The answer is 20."
    assert calculator_skill.handle("25 * 4") == "The answer is 100."
    assert calculator_skill.handle("100 / 5") == "The answer is 20.0."
    assert calculator_skill.handle("50 minus 18") == "The answer is 32."
    assert calculator_skill.handle("7 times 9") == "The answer is 63."
    assert calculator_skill.handle("calculate 83 + 29") == "The answer is 112."