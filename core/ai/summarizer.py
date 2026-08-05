"""
Conversation Summarizer

Creates compact summaries of long conversations.
"""

from core.ai.service import ai_service
from core.logger import logger


class ConversationSummarizer:

    def summarize(
        self,
        conversation: str,
    ) -> str:
        """
        Summarize a conversation.
        """

        prompt = f"""
Summarize the following conversation.

Requirements:

- Keep important facts.
- Keep user preferences.
- Keep ongoing projects.
- Keep goals.
- Maximum 150 words.

Conversation:

{conversation}
"""

        logger.info(
            "Generating conversation summary..."
        )

        return ai_service.chat(prompt)


summarizer = ConversationSummarizer()