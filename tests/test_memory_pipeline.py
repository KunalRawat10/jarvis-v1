from core.memory.manager import memory_manager

memory_manager.process_conversation(
    "My name is Kunal.",
    "Nice to meet you!"
)

print(
    memory_manager.retrieve_context(
        "Who am I?"
    )
)