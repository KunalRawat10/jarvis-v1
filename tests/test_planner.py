import pytest
from core.skills.planner import skill_planner

def test_skill_planner():
    skill, score = skill_planner.plan("Open Chrome")
    assert skill is not None
    assert score >= 0