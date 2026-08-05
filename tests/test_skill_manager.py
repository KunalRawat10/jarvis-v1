from core.skills.base import Skill
from core.skills.manager import skill_manager


class DemoSkill(Skill):

    @property
    def name(self):
        return "demo"

    def can_handle(self, prompt):
        return "hello" in prompt.lower()

    def handle(self, prompt):
        return "Demo skill executed."


skill_manager.register(
    DemoSkill()
)

print(
    skill_manager.list_skills()
)

print(
    skill_manager.handle("Hello")
)

print(
    skill_manager.handle("Open Chrome")
)
