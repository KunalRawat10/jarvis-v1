from core.skills.manager import skill_manager
from core.skills.launcher import LauncherSkill

skill_manager.register(
    LauncherSkill()
)

print(
    skill_manager.handle(
        "Open Notepad"
    )
)

print(
    skill_manager.handle(
        "Open Chrome"
    )
)