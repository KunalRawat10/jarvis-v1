import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from core.router import handle_request
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.memory.middleware import memory_middleware
from core.memory.storage import storage
from core.memory.vector_index import vector_index
from core.search.bing import BingProvider
from core.search.duckduckgo import DuckDuckGoProvider
from core.skills.web_search import web_search_skill
from core.notes.manager import notes_manager


@pytest.fixture(autouse=True)
def isolate_environment(tmp_path, monkeypatch):
    """Isolate memory storage and notes in temporary directory."""
    mem_dir = tmp_path / "memory"
    mem_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(storage, "root", mem_dir)

    notes_dir = tmp_path / "Notes"
    notes_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(notes_manager, "notes_dir", notes_dir)
    notes_manager.active_note = None

    vector_index.invalidate()
    vector_index.entries = []
    yield


def test_bing_web_search_success():
    """Verify BingProvider search returns actual search results."""
    provider = BingProvider()
    res = provider.search("latest NVIDIA news", max_results=5)
    assert res.success is True
    assert len(res.results) > 0
    assert "nvidia" in res.results[0].title.lower() or "nvidia" in res.results[0].snippet.lower() or "ndtv" in res.results[0].title.lower() or "news" in res.results[0].title.lower()


def test_failed_web_search_returns_deterministic_error_without_ai():
    """Verify web search failure returns deterministic string without calling AI."""
    with patch("core.search.service.web_search_service.search") as mock_search, \
         patch("core.ai.ai.ask_ai") as mock_ai, \
         patch("core.ai.service.ai_service.chat") as mock_ai_chat:

        mock_search.return_value = MagicMock(success=False, error_message="HTTP status 503", results=[])

        reply = web_search_skill.handle("Search the web for latest NVIDIA news")
        assert reply == "I couldn't access web search right now."
        mock_ai.assert_not_called()
        mock_ai_chat.assert_not_called()


def test_noise_interjections_route_locally_with_zero_ai():
    """Verify interjections and acknowledgements produce local responses with 0 AI calls."""
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_chat:
        noise_queries = ["Oh!", "Hmm.", "Ah.", "Okay.", "Thanks."]
        for query in noise_queries:
            assert classifier.classify(query) == Intent.IGNORE
            handled, reply = handle_request(query)
            assert handled is True
            assert reply is not None
            assert len(reply) > 0
            mock_ai.assert_not_called()
            mock_ai_chat.assert_not_called()


def test_memory_write_and_recall_lifecycle_with_zero_ai():
    """Verify dog memory write, recall, and missing memory queries return 0 AI calls."""
    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_chat:
        # A. Missing dog memory query before write
        missing_query = "What's my dog's name?"
        assert classifier.classify(missing_query) == Intent.MEMORY
        mem_reply_missing = memory_middleware.search(missing_query)
        assert mem_reply_missing == "I don't have that saved in my memory."
        mock_ai.assert_not_called()

        # B. Memory write
        write_cmd = "Remember, my dog's name is Tyson."
        handled, _ = handle_request(write_cmd)
        write_reply = memory_middleware.process_write(write_cmd)
        assert write_reply is not None
        assert "tyson" in write_reply.lower()
        mock_ai.assert_not_called()

        # C. Rebuild index and recall
        vector_index.build()
        recall_reply = memory_middleware.search(missing_query)
        assert recall_reply is not None
        assert "tyson" in recall_reply.lower()
        mock_ai.assert_not_called()


def test_contextual_note_writing_variations_with_zero_ai():
    """Verify STT variations for contextual note writing route locally with 0 AI calls."""
    notes_manager.create_note("test6")

    variations = [
        "Write, hello inside it.",
        "Write hello inside it.",
        "Write hello in it.",
        "Write hello to it.",
        "Add hello to the note.",
        "Put hello in the note.",
    ]

    with patch("core.ai.ai.ask_ai") as mock_ai, patch("core.ai.service.ai_service.chat") as mock_ai_chat:
        for cmd in variations:
            assert classifier.classify(cmd) == Intent.NOTES
            handled, reply = handle_request(cmd)
            assert handled is True
            assert reply is not None
            assert "test6" in reply.lower() or "note" in reply.lower()
            mock_ai.assert_not_called()
            mock_ai_chat.assert_not_called()


def test_general_writing_request_routes_to_ai():
    """Verify general writing requests like 'Write a Python program...' route to AI."""
    cmd = "Write a Python program that sorts a list."
    assert classifier.classify(cmd) == Intent.AI


def test_app_launcher_noise_prefix_routes_locally():
    """Verify STT noise prefix app queries route to LAUNCHER with 0 AI calls."""
    with patch("subprocess.Popen") as mock_popen, patch("core.ai.ai.ask_ai") as mock_ai:
        handled, reply = handle_request("Plus, chrome.")
        assert handled is True
        assert "Opening Chrome" in reply
        mock_ai.assert_not_called()
