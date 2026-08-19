import pytest
from core.ai.context import context

def test_ai_context():
    context.clear()
    context.add_user("Hello")
    context.add_assistant("Hi!")
    prompt = context.build_prompt()
    assert "User: Hello" in prompt
    assert "Jarvis: Hi!" in prompt


def test_context_multi_turn_history():
    context.clear()
    context.add_user("What is the capital of Mongolia?")
    context.add_assistant("Ulaanbaatar is the capital of Mongolia.")
    context.add_user("Explain why it is the capital.")
    context.add_assistant("It was established as a nomadic Buddhist monastic center.")

    prompt = context.build_prompt()
    assert "User: What is the capital of Mongolia?" in prompt
    assert "Jarvis: Ulaanbaatar is the capital of Mongolia." in prompt
    assert "User: Explain why it is the capital." in prompt
    assert "Jarvis: It was established as a nomadic Buddhist monastic center." in prompt


def test_context_pop_last_user():
    context.clear()
    context.add_user("What is the capital of Mongolia?")
    assert len(context.get_history()) == 1
    context.pop_last_user()
    assert len(context.get_history()) == 0


def test_ai_error_rollback_context(monkeypatch):
    from core.ai.ai import ask_ai
    from core.ai.service import ai_service

    context.clear()

    def mock_chat_raise_error(prompt):
        raise RuntimeError("API Error")

    monkeypatch.setattr(ai_service, "chat", mock_chat_raise_error)

    reply = ask_ai("Tell me something that fails")
    assert "couldn't contact the ai provider" in reply.lower() or "error" in reply.lower()
    # Verify the failed user turn was popped and not left in context
    assert len(context.get_history()) == 0


def test_context_clear_resets_history_and_summary():
    context.clear()
    context.add_user("Hello")
    context.summary = "Old summary"
    context.clear()
    assert len(context.get_history()) == 0
    assert context.summary == ""