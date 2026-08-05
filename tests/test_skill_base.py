from core.skills.base import Skill


class DemoSkill(Skill):

    @property
    def name(self):
        return "demo"

    def can_handle(self, prompt):
        return True

    def handle(self, prompt):
        return "Working"


demo = DemoSkill()

print(demo.name)
print(demo.can_handle("hello"))
print(demo.handle("hello"))