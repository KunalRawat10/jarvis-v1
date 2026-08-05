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

    def clear(self):

        self.messages.clear()

        self.summary = ""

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