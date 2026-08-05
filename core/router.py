"""
Jarvis Router

Routes requests to registered skills.
"""

from core.skills.manager import skill_manager
from core.skills.launcher import LauncherSkill


# ---------------------------------------------------------
# Register Skills
# ---------------------------------------------------------

skill_manager.register(
    LauncherSkill()
)


def handle_request(prompt):
    """
    Route the request through the Skill Manager.

    Returns:
        handled (bool)
        response (str | None)
    """

    handled, response = skill_manager.handle(prompt)

    if handled:
        return True, response

    return False, None