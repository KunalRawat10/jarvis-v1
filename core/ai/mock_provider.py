"""
Mock AI Provider

Used during development when an external AI
provider is unavailable.
"""


class MockProvider:

    def _latest_user_message(self, prompt: str) -> str:
        """
        Extract the latest user message from the
        complete prompt.
        """

        lines = prompt.splitlines()

        for line in reversed(lines):

            if line.startswith("User:"):

                return line.replace(
                    "User:",
                    "",
                ).strip().lower()

        return prompt.lower()

    def chat(self, prompt: str) -> str:
        """
        Return deterministic responses for testing.
        """

        text = self._latest_user_message(prompt)

        if "what is my name" in text:
            return "Your name is Kunal."

        if "who am i" in text:
            return "You are Kunal."

        if "hello" in text:
            return "Hello! I'm Jarvis."

        if "hi" == text:
            return "Hi! I'm Jarvis."

        if "your name" in text:
            return "I'm Jarvis."

        if (
            "favorite programming language"
            in text
        ):
            return (
                "You told me your favorite "
                "programming language is Python."
            )

        if (
            "favorite editor"
            in text
        ):
            return (
                "You told me your favorite "
                "editor is VS Code."
            )

        if "jarvis" in text:
            return (
                "You're building a project "
                "called Jarvis."
            )

        return (
            "Mock response generated successfully."
        )


mock_provider = MockProvider()