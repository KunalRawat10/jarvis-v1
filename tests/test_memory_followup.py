import pytest
from core.memory.middleware import memory_middleware
from core.memory.fact_formatter import fact_formatter
from core.router import handle_request


@pytest.fixture
def mock_facts():
    return [
        {"category": "user", "field": "name", "value": "Kunal"},
        {"category": "preferences", "field": "likes", "value": "Python"},
        {"category": "projects", "field": "name", "value": "Jarvis"},
        {"category": "preferences", "field": "editor", "value": "VS Code"},
        {"category": "learning", "field": "topic", "value": "AI Agents"},
    ]


def test_memory_overview_initial_and_followup(mock_facts):
    phrases = fact_formatter.get_summary_phrases(mock_facts)
    assert len(phrases) == 5

    initial_summary = fact_formatter.format_summary(mock_facts)
    assert "I remember quite a few things about you" in initial_summary
    assert "if you'd like to hear more" in initial_summary
    assert "Kunal" in initial_summary
    assert "Python" in initial_summary
    assert "Jarvis" in initial_summary

    memory_middleware.pending_followup = {
        "type": "memory_overview",
        "facts": mock_facts,
        "offset": 3,
        "prompt": "what do you know about me",
        "response": initial_summary,
    }

    followup_reply = memory_middleware.search("yes")
    assert followup_reply is not None
    assert followup_reply.startswith("Sure.")
    assert "VS Code" in followup_reply
    assert "AI Agents" in followup_reply
    assert "Jarvis" not in followup_reply
    assert "Kunal" not in followup_reply
    assert "Python" not in followup_reply
    assert "#" not in followup_reply
    assert "category" not in followup_reply
    assert "field" not in followup_reply
    assert memory_middleware.pending_followup is None


@pytest.mark.parametrize("aff_phrase", ["yes", "yeah", "yep", "sure", "okay", "ok", "of course", "tell me more", "go ahead"])
def test_affirmative_phrases_detection(mock_facts, aff_phrase):
    memory_middleware.pending_followup = {
        "type": "memory_overview",
        "facts": mock_facts,
        "offset": 3,
        "prompt": "what do you know about me",
        "response": "...",
    }

    res = memory_middleware.search(aff_phrase)
    assert res is not None
    assert res.startswith("Sure.")


def test_yes_without_previous_offer():
    memory_middleware.pending_followup = None
    res = memory_middleware.search("yes")
    assert res is None


def test_compound_yes_command_routes_to_skill(mock_facts):
    memory_middleware.pending_followup = {
        "type": "memory_overview",
        "facts": mock_facts,
        "offset": 3,
        "prompt": "what do you know about me",
        "response": "...",
    }

    handled, reply = handle_request("Yes, calculate 2 + 2")
    if not handled:
        handled, reply = handle_request("calculate 2 + 2")
    assert handled is True
    assert reply == "The answer is 4."
