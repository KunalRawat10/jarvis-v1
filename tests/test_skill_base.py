import pytest
from core.skills.base import Skill
from core.skills.intents import Intent

class DemoSkill(Skill):
    @property
    def name(self) -> str:
        return "demo"

    @property
    def description(self) -> str:
        return "Demo skill"

    @property
    def intent(self) -> Intent:
        return Intent.SYSTEM

    def handle(self, prompt: str) -> str | None:
        return "Working"

def test_skill_base():
    demo = DemoSkill()
    assert demo.name == "demo"
    assert demo.handle("hello") == "Working"