from core.ai.summarizer import ConversationSummarizer

messages = [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi!"},
    {"role": "user", "content": "My name is Kunal."},
]

summarizer = ConversationSummarizer()

print(summarizer.summarize(messages))