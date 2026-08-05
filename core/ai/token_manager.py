"""
Token / Context Window Manager

Keeps only the most recent conversation within a
maximum character limit.

(Characters are used as a lightweight approximation
of tokens to avoid extra dependencies.)
"""


class TokenManager:
    def __init__(self, max_chars: int = 6000):
        self.max_chars = max_chars

    def trim(self, messages: list[dict]) -> list[dict]:
        """
        Trim conversation so total content length
        stays within max_chars.
        """

        if not messages:
            return []

        total = 0
        kept = []

        # Walk backwards (newest first)
        for message in reversed(messages):

            text = message.get("content", "")

            length = len(text)

            if total + length > self.max_chars:
                break

            kept.append(message)

            total += length

        # Restore original order
        kept.reverse()

        return kept