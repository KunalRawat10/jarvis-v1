from core.ai.mock_provider import mock_provider

print(
    mock_provider.chat(
        "What is my name?"
    )
)

print(
    mock_provider.chat(
        "Tell me about Jarvis."
    )
)

print(
    mock_provider.chat(
        "Hello"
    )
)