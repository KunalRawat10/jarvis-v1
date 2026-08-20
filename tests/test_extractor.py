import pytest
from core.memory.extractor import extractor


def test_fact_extractor_basic():
    res = extractor.extract("My favorite editor is VS Code")
    assert isinstance(res, list)
    assert len(res) == 1
    assert res[0]["category"] == "preferences"
    assert res[0]["field"] == "favorite_editor"
    assert res[0]["value"] == "vs code"


def test_fact_extractor_all_canonical_domains():
    # 1. Profile Name
    res = extractor.extract("My name is Kunal.")
    assert len(res) == 1
    assert res[0] == {"category": "profile", "filename": "user", "field": "name", "value": "kunal"}

    # 2. Birthday
    res = extractor.extract("Remember my birthday is October 5th.")
    assert len(res) == 1
    assert res[0] == {"category": "profile", "filename": "user", "field": "birthday", "value": "october 5th"}

    # 3. Favorite Programming Language
    res = extractor.extract("My favorite programming language is Rust.")
    assert len(res) == 1
    assert res[0] == {"category": "preferences", "filename": "preferences", "field": "favorite_programming_language", "value": "rust"}

    # 4. Likes & Dislikes
    res = extractor.extract("I love dark mode.")
    assert len(res) == 1
    assert res[0] == {"category": "preferences", "filename": "preferences", "field": "likes", "value": "dark mode"}

    res = extractor.extract("I dislike light mode.")
    assert len(res) == 1
    assert res[0] == {"category": "preferences", "filename": "preferences", "field": "dislikes", "value": "light mode"}

    # 5. Projects
    res = extractor.extract("I am building Jarvis AI assistant.")
    assert len(res) == 1
    assert res[0] == {"category": "projects", "filename": "project", "field": "building", "value": "jarvis ai assistant"}

    # 6. Learning Topic
    res = extractor.extract("I am learning Quantum Computing.")
    assert len(res) == 1
    assert res[0] == {"category": "knowledge", "filename": "learning", "field": "topic", "value": "quantum computing"}


def test_fact_extractor_unrelated_text_returns_empty():
    assert extractor.extract("What is the weather today?") == []
    assert extractor.extract("Hello world") == []
    assert extractor.extract("Calculate 25 + 5") == []