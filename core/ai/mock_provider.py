"""
Mock AI Provider

Used during development when an external AI
provider is unavailable.
"""


class MockProvider:

    def chat(self, prompt: str) -> str:
        """
        Return deterministic responses for testing.
        """

        text = prompt.lower()

        if "hello" in text:
            return "Hello! I'm Jarvis."

        if "your name" in text:
            return "I'm Jarvis."

        if "favorite programming language" in text:
            return "You previously told me your favorite programming language is Python."

        if "what is my name" in text:
            return "Your name is Kunal."

        if "jarvis" in text:
            return "You're building a project called Jarvis."

        return (
            "Mock response generated successfully."
        )


mock_provider = MockProvider()