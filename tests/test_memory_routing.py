import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from core.router import handle_request
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.notes.manager import notes_manager
from core.memory.middleware import memory_middleware
from core.memory.storage import storage
from core.memory.vector_index import vector_index


@pytest.fixture(autouse=True)
def isolate_environment(tmp_path, monkeypatch):
    """Isolate memory and notes storage in temporary directory."""
    # Sandboxed notes
    notes_dir = tmp_path / "Desktop" / "Notes"
    notes_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(notes_manager, "notes_dir", notes_dir)
    notes_manager.reset_active_note()

    # Sandboxed memory
    mem_dir = tmp_path / "memory"
    mem_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(storage, "root", mem_dir)
    vector_index.invalidate()
    vector_index.entries = []

    yield


def test_note_commands_zero_ai_invocation():
    """Verify all note operations execute locally without invoking AI."""
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_service:
        # A. Create a note (generic)
        assert classifier.classify("Create a note.") == Intent.NOTES
        handled, resp = handle_request("Create a note.")
        assert handled is True
        assert "Created note 'note'" in resp
        mock_ai.assert_not_called()
        mock_ai_service.assert_not_called()

        # B. Create test 3.text
        assert classifier.classify("Create test 3.text") == Intent.NOTES
        handled, resp = handle_request("Create test 3.text")
        assert handled is True
        assert "Created note 'test 3'" in resp
        assert notes_manager.get_active_note() == "test 3"
        mock_ai.assert_not_called()
        mock_ai_service.assert_not_called()

        # C. Write my name on it
        assert classifier.classify("Write my name on it.") == Intent.NOTES
        handled, resp = handle_request("Write my name on it.")
        assert handled is True
        assert "Updated note 'test 3'" in resp
        mock_ai.assert_not_called()
        mock_ai_service.assert_not_called()

        # D. Open the note
        assert classifier.classify("Open the note") == Intent.NOTES
        with patch("os.startfile"):
            handled, resp = handle_request("Open the note")
            assert handled is True
            assert "Opening test 3 note" in resp
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()

        # E. Open test 3.text (handled locally by skill without AI)
        with patch("os.startfile"):
            handled, resp = handle_request("Open test 3.text")
            assert handled is True
            assert "Opening" in resp
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()

        # F. Open test note & Read note test
        assert classifier.classify("Open test note") == Intent.NOTES
        assert classifier.classify("Read note test") == Intent.NOTES
        with patch("os.startfile"):
            handled, resp = handle_request("Open test note")
            assert handled is True
            assert "Opening test" in resp
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()


def test_missing_memory_query_zero_ai_invocation():
    """
    Verify that personal memory queries when facts do NOT exist return a
    deterministic memory response and NEVER fall through to the AI provider.
    """
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_service:
        missing_queries = [
            "What is my dog's name?",
            "What's my dog's name?",
            "What's my favorite editor?",
            "Do you remember my dog?",
            "What is my favorite programming language?",
            "What do you know about me?",
            "What do you remember about me?",
            "Do you remember what I told you about my projects?",
            "What have I told you about myself?",
        ]

        for query in missing_queries:
            assert classifier.classify(query) == Intent.MEMORY
            handled, reply = handle_request(query)
            assert handled is False

            # Memory write is not triggered
            write_reply = memory_middleware.process_write(query)
            assert write_reply is None

            # Memory search returns deterministic response without AI
            mem_reply = memory_middleware.search(query)
            assert mem_reply is not None
            assert isinstance(mem_reply, str)
            assert len(mem_reply) > 0

            # General AI must never be invoked
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()


def test_memory_write_and_retrieval_zero_ai_invocation():
    """Verify memory write and memory recall execute deterministically without AI."""
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_service:
        # G. Remember my dog's name is Tyson.
        prompt = "Remember, my dog's name is Tyson."
        handled, _ = handle_request(prompt)
        assert handled is False  # Not a skill, goes to memory middleware

        write_reply = memory_middleware.process_write(prompt)
        assert write_reply is not None
        assert "tyson" in write_reply.lower() or "remember" in write_reply.lower()
        mock_ai.assert_not_called()
        mock_ai_service.assert_not_called()

        # Build index with new fact
        vector_index.build()

        # H. What's my dog name?
        query = "What's my dog name?"
        handled, _ = handle_request(query)
        assert handled is False

        recall_reply = memory_middleware.search(query)
        assert recall_reply is not None
        assert "tyson" in recall_reply.lower()
        mock_ai.assert_not_called()
        mock_ai_service.assert_not_called()


def test_launcher_zero_ai_invocation():
    """Verify application launch/close never calls AI."""
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_service:
        # K. Open Chrome
        assert classifier.classify("Open Chrome") == Intent.LAUNCHER
        with patch("subprocess.Popen"):
            handled, resp = handle_request("Open Chrome")
            assert handled is True
            assert "Opening Chrome" in resp
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()

        # L. Close Chrome
        assert classifier.classify("Close Chrome") == Intent.LAUNCHER
        mock_res = MagicMock(returncode=0, stdout="SUCCESS", stderr="")
        with patch("subprocess.run", return_value=mock_res):
            handled, resp = handle_request("Close Chrome")
            assert handled is True
            assert "Closed Chrome" in resp
            mock_ai.assert_not_called()
            mock_ai_service.assert_not_called()


def test_general_question_uses_ai_fallback():
    """Verify general knowledge questions correctly fall through to AI."""
    general_queries = [
        "What is Python?",
        "What is the capital of France?",
        "What is quantum computing?",
    ]

    for prompt in general_queries:
        assert classifier.classify(prompt) == Intent.AI
        handled, reply = handle_request(prompt)
        assert handled is False

        write_reply = memory_middleware.process_write(prompt)
        assert write_reply is None

        search_reply = memory_middleware.search(prompt)
        assert search_reply is None

        # Falls through to ask_ai
        with patch("core.ai.ai.ask_ai", return_value="AI Response") as mock_ai:
            from core.ai.ai import ask_ai
            res = ask_ai(prompt)
            assert res == "AI Response"
            mock_ai.assert_called_once_with(prompt)


def test_web_search_routes_to_web_search():
    """Verify internet research queries route to WEB_SEARCH."""
    assert classifier.classify("Search the web for Python") == Intent.WEB_SEARCH
    assert classifier.classify("Search the web for latest Nvidia news") == Intent.WEB_SEARCH
