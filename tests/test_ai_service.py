import os
import pytest
from core.ai.service import ai_service


def test_ai_service_mock():
    ai_service.set_provider("mock")
    assert ai_service.provider == "mock"
    assert ai_service.client is None
    res = ai_service.chat("Hello")
    assert isinstance(res, str)


def test_provider_selection_mock_no_client():
    ai_service.set_provider("mock")
    assert ai_service.provider == "mock"
    assert ai_service.client is None


def test_missing_api_key_raises_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(ValueError, match="GEMINI_API_KEY environment variable is missing"):
        ai_service.set_provider("gemini")
    # Reset back to mock for subsequent tests
    ai_service.set_provider("mock")


def test_valid_api_key_initializes_client(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test_mock_key_12345")
    monkeypatch.setattr("google.genai.Client", lambda api_key: "mock_client")
    ai_service.set_provider("gemini")
    assert ai_service.provider == "gemini"
    assert ai_service.client == "mock_client"
    # Reset back to mock for subsequent tests
    ai_service.set_provider("mock")


def test_configured_gemini_model_passed_to_client(monkeypatch):
    from config.settings import MODEL_NAME
    assert MODEL_NAME == "gemini-3.6-flash"

    captured = {}

    class MockResponse:
        text = "Mocked Gemini Response"

    class MockModels:
        def generate_content(self, model, contents):
            captured["model"] = model
            captured["contents"] = contents
            return MockResponse()

    class MockClient:
        models = MockModels()

    monkeypatch.setenv("GEMINI_API_KEY", "test_key_123")
    monkeypatch.setattr("google.genai.Client", lambda api_key: MockClient())

    ai_service.set_provider("gemini")
    reply = ai_service.chat("Hello Gemini")

    assert reply == "Mocked Gemini Response"
    assert captured["model"] == "gemini-3.6-flash"

    # Reset provider back to mock
    ai_service.set_provider("mock")


def test_invalid_provider_raises_error():
    with pytest.raises(ValueError, match="Unknown provider"):
        ai_service.set_provider("invalid_provider")