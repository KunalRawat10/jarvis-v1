"""
Ignore Skill

Handles conversational interjections, acknowledgements,
and filler noise locally without invoking AI providers.
"""

from core.ai.context import context
from core.skills.base import Skill
from core.skills.intents import Intent


class IgnoreSkill(Skill):

    @property
    def name(self) -> str:
        return "ignore"

    @property
    def description(self) -> str:
        return "Intercept filler words, acknowledgements, and noise without AI."

    @property
    def intent(self) -> Intent:
        return Intent.IGNORE

    def handle(self, prompt: str) -> str | None:
        text = prompt.lower().strip()
        for ch in ".!,?;:":
            text = text.replace(ch, "")
        text = text.strip()

        if text in ("thanks", "thank you", "thanks jarvis", "thank you jarvis"):
            reply = "You're welcome!"
            context.record_skill(Intent.IGNORE, "ignore", reply)
            return reply

        if text in ("okay", "ok", "alright", "got it", "cool"):
            reply = "Got it."
            context.record_skill(Intent.IGNORE, "ignore", reply)
            return reply

        # Pure noise / interjections: "oh", "hmm", "ah", "huh", "aha"
        reply = "I'm listening."
        context.record_skill(Intent.IGNORE, "ignore", reply)
        return reply


ignore_skill = IgnoreSkill()
