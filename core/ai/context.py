"""
Conversation Context

Stores recent conversation history and
automatically summarizes old conversations.
"""

from config.prompts import SYSTEM_PROMPT
from core.ai.summarizer import summarizer
from core.ai.token_manager import TokenManager


class ConversationContext:

    def __init__(self):

        self.messages = []

        self.summary = ""

        self.token_manager = TokenManager(
            max_chars=6000
        )

        # Structured skill state for Conversation Intelligence v2
        self.last_skill_intent = None
        self.last_skill_name = None
        self.last_skill_result = None
        self.last_action_target = None
        self.last_skill_timestamp = 0.0

    def record_skill(
        self,
        intent,
        skill_name: str,
        result=None,
        target: str | None = None,
    ):
        """
        Record the successful execution of a deterministic skill.
        Preserves last_skill_result (calculator) and last_action_target (launcher) independently.
        """
        import time
        from core.skills.intents import Intent

        self.last_skill_intent = intent
        self.last_skill_name = skill_name
        self.last_skill_timestamp = time.time()

        if intent == Intent.CALCULATOR or isinstance(result, (int, float)):
            self.last_skill_result = result

        if target is not None:
            self.last_action_target = target

    def get_last_skill_result(self, max_age_seconds: float = 300.0):
        """
        Get the result of the last successful skill execution if within max age.
        """
        import time
        if (
            self.last_skill_result is not None
            and (time.time() - self.last_skill_timestamp) <= max_age_seconds
        ):
            return self.last_skill_result
        return None

    def get_last_action_target(self, max_age_seconds: float = 300.0) -> str | None:
        """
        Get the target of the last action (e.g. app/file) if within max age.
        """
        import time
        if (
            self.last_action_target is not None
            and (time.time() - self.last_skill_timestamp) <= max_age_seconds
        ):
            return self.last_action_target
        return None

    def clear_skill_state(self):
        """
        Reset structured skill state.
        """
        self.last_skill_intent = None
        self.last_skill_name = None
        self.last_skill_result = None
        self.last_action_target = None
        self.last_skill_timestamp = 0.0

    def add_user(
        self,
        text: str,
    ):

        self.messages.append(
            {
                "role": "user",
                "content": text,
            }
        )

        self._compress()

    def add_assistant(
        self,
        text: str,
    ):

        self.messages.append(
            {
                "role": "assistant",
                "content": text,
            }
        )

        self._compress()

    def pop_last_user(self):
        """
        Roll back the most recent user turn if an AI call fails.
        """

        if self.messages and self.messages[-1].get("role") == "user":

            self.messages.pop()

    def clear(self):

        self.messages.clear()

        self.summary = ""

        self.clear_skill_state()

    def build_prompt(self):

        prompt = SYSTEM_PROMPT + "\n\n"

        if self.summary:

            prompt += (
                "Conversation Summary:\n"
            )

            prompt += self.summary

            prompt += "\n\n"

        for msg in self.messages:

            role = (
                "User"
                if msg["role"] == "user"
                else "Jarvis"
            )

            prompt += (
                f"{role}: "
                f"{msg['content']}\n"
            )

        return prompt.strip()

    def get_history(self):

        return self.messages.copy()

    def _compress(self):
        """
        Automatically summarize old messages.
        """

        self.messages = self.token_manager.trim(
            self.messages
        )

        if len(self.messages) < 20:
            return

        conversation = ""

        for msg in self.messages[:10]:

            role = (
                "User"
                if msg["role"] == "user"
                else "Jarvis"
            )

            conversation += (
                f"{role}: "
                f"{msg['content']}\n"
            )

        self.summary = summarizer.summarize(
            conversation
        )

        self.messages = self.messages[10:]


context = ConversationContext()