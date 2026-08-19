"""
Tests for Conversational Memory Formatting & Memory vs AI Routing
"""

import pytest
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.memory.middleware import memory_middleware
from core.memory.fact_formatter import fact_formatter


def test_memory_vs_ai_classification():
    assert classifier.classify("What do you know about me?") == Intent.MEMORY
    assert classifier.classify("Tell me about me") == Intent.MEMORY
    assert classifier.classify("Who am I?") == Intent.MEMORY

    # General questions map to AI
    assert classifier.classify("What is Python?") == Intent.AI
    assert classifier.classify("What do you know?") == Intent.AI


def test_overview_memory_response_formatting():
    res = memory_middleware.search("What do you know about me?")
    assert res is not None
    
    # Must NOT expose raw Markdown or category/field headings
    assert "#" not in res
    assert "##" not in res
    assert "Category:" not in res
    assert "Field:" not in res


def test_single_fact_formatting():
    fact = {"category": "preferences", "field": "favorite editor", "value": "VS Code"}
    formatted = fact_formatter.format(fact)
    assert formatted == "Your favorite editor is VS Code."
    assert "#" not in formatted

    # Disambiguate user name vs project name by category
    project_fact = {"category": "projects", "field": "name", "value": "Jarvis"}
    assert fact_formatter.format(project_fact) == "You're working on Jarvis."

    user_fact = {"category": "profile", "field": "name", "value": "Kunal"}
    assert fact_formatter.format(user_fact) == "Your name is Kunal."


def test_natural_fact_grouping():
    facts = [
        {"category": "preferences", "field": "likes", "value": "Python"},
        {"category": "preferences", "field": "likes", "value": "coffee"},
        {"category": "preferences", "field": "favorite editor", "value": "VS Code"},
        {"category": "projects", "field": "name", "value": "Jarvis"},
    ]
    summary = fact_formatter.format_summary(facts)
    assert summary == "You like Python and coffee, you prefer VS Code, and you're working on Jarvis."


def test_unknown_memory_question():
    res = fact_formatter.format(None)
    assert "don't think you've told me that yet" in res.lower() or "couldn't find" in res.lower()


def test_no_fabricated_facts_in_summary():
    facts = [
        {"category": "profile", "field": "name", "value": "Kunal"},
        {"category": "preferences", "field": "likes", "value": "Python"},
    ]
    summary = fact_formatter.format_summary(facts)
    
    # Facts present
    assert "kunal" in summary.lower()
    assert "python" in summary.lower()
    
    # No headings
    assert "#" not in summary
    assert "##" not in summary
    
    # No extra fabricated facts
    assert "coffee" not in summary.lower()
    assert "java" not in summary.lower()
