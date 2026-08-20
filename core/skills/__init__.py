"""
Skill Registration

All Jarvis skills are registered here.
"""

from core.skills.registry import registry
from core.skills.notes import notes_skill
from core.skills.launcher import launcher_skill
from core.skills.browser import browser_skill
from core.skills.calculator import calculator_skill
from core.skills.filesystem import filesystem_skill
from core.skills.web_search import web_search_skill
from core.skills.ignore import ignore_skill


registry.register(launcher_skill)
registry.register(browser_skill)
registry.register(calculator_skill)
registry.register(filesystem_skill)
registry.register(notes_skill)
registry.register(web_search_skill)
registry.register(ignore_skill)