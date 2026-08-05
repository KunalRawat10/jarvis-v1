from core.ai.summarizer import summarizer

conversation = """
User: My name is Kunal.
Jarvis: Nice to meet you.

User: I am building Jarvis.
Jarvis: That's a great project.

User: My favorite programming language is Python.
Jarvis: I'll remember that.
"""

print(
    summarizer.summarize(
        conversation
    )
)