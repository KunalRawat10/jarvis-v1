"""
Conversation summarizer.

For now, this is a placeholder implementation.
Later it will use Gemini to generate intelligent summaries.
"""


class ConversationSummarizer:

    def summarize(self, messages: list[dict]) -> str:

        if not messages:
            return ""

        summary = []

        for message in messages:

            role = "User" if message["role"] == "user" else "Jarvis"

            summary.append(f"{role}: {message['content']}")

        return "\n".join(summary)