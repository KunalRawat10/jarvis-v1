from config.prompts import SYSTEM_PROMPT
from core.ai.token_manager import TokenManager


class ConversationContext:
    """
    Stores the conversation history and prepares it for Gemini.
    """

    def __init__(self):
        self.messages = []
        self.token_manager = TokenManager(max_chars=6000)

    def add_user(self, text: str):
        self.messages.append(
            {
                "role": "user",
                "content": text,
            }
        )

        self.messages = self.token_manager.trim(self.messages)

    def add_assistant(self, text: str):
        self.messages.append(
            {
                "role": "assistant",
                "content": text,
            }
        )

        self.messages = self.token_manager.trim(self.messages)

    def clear(self):
        self.messages.clear()

    def build_prompt(self) -> str:
        """
        Build the prompt from the current conversation.
        """

        prompt = SYSTEM_PROMPT + "\n\n"

        for msg in self.messages:

            role = "User" if msg["role"] == "user" else "Jarvis"

            prompt += f"{role}: {msg['content']}\n"

        return prompt.strip()

    def get_history(self):
        """
        Return structured conversation history.
        """

        return self.messages.copy()


context = ConversationContext()