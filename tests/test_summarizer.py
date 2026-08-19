from core.ai.service import ai_service
from core.ai.summarizer import summarizer

def test_ai_summarizer(monkeypatch):
    monkeypatch.setattr(ai_service, "chat", lambda prompt: "Summary of conversation.")
    conversation = "User: Hello\nJarvis: Hi!"
    res = summarizer.summarize(conversation)
    assert res == "Summary of conversation."