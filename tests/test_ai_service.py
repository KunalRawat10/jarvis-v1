from core.ai.service import ai_service

ai_service.set_provider("mock")

print(
    ai_service.chat(
        "Hello"
    )
)

print(
    ai_service.chat(
        "What is my name?"
    )
)

print(
    ai_service.chat(
        "Tell me about Jarvis."
    )
)