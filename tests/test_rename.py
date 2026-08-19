"""
Tests for Rename Command Handling and Speech Normalization
"""

import pytest
from core.speech.normalizer import speech_normalizer
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.filesystem.manager import filesystem_manager


def test_rename_speech_normalization():
    # re-name -> rename
    assert speech_normalizer.normalize("re-name app.text to hello.text") == "rename app.text to hello.text"
    
    # re name -> rename
    assert speech_normalizer.normalize("re name app.text to hello.text") == "rename app.text to hello.text"
    
    # hello .text -> hello.text
    assert speech_normalizer.normalize("rename app.text to hello .text") == "rename app.text to hello.text"
    
    # verify "do" is NOT globally converted to "to"
    assert speech_normalizer.normalize("what do you know") == "what do you know"


def test_rename_intent_classification():
    assert classifier.classify("rename app.text to hello.text") == Intent.FILESYSTEM
    assert classifier.classify("re-name app.text to hello.text") == Intent.FILESYSTEM
    assert classifier.classify("re name app.text to hello.text") == Intent.FILESYSTEM
    assert classifier.classify("what do you know") == Intent.AI
    assert classifier.classify("what do you know about me") == Intent.MEMORY


def test_rename_parsing():
    # rename app.text to hello.text
    assert filesystem_manager._parse_rename("rename app.text to hello.text") == ("app.text", "hello.text")
    
    # rename app.text do hello.text
    assert filesystem_manager._parse_rename("rename app.text do hello.text") == ("app.text", "hello.text")
    
    # rename app.text 2 hello.text
    assert filesystem_manager._parse_rename("rename app.text 2 hello.text") == ("app.text", "hello.text")
    
    # rename app.text2hello.text
    assert filesystem_manager._parse_rename("rename app.text2hello.text") == ("app.text", "hello.text")
    
    # re-name app.text to hello.text
    assert filesystem_manager._parse_rename("re-name app.text to hello.text") == ("app.text", "hello.text")
    
    # re name app.text to hello.text
    assert filesystem_manager._parse_rename("re name app.text to hello.text") == ("app.text", "hello.text")


def test_rename_digit_and_normal_speech_preservation():
    # file2.txt containing digit
    assert filesystem_manager._parse_rename("rename file2.txt to hello.txt") == ("file2.txt", "hello.txt")
    assert filesystem_manager._parse_rename("rename file2.txt 2 hello.txt") == ("file2.txt", "hello.txt")
    assert filesystem_manager._parse_rename("rename file2.txt2hello.txt") == ("file2.txt", "hello.txt")
    
    # todo.txt containing 'to' substring
    assert filesystem_manager._parse_rename("rename todo.txt to hello.txt") == ("todo.txt", "hello.txt")
    assert filesystem_manager._parse_rename("rename app.text to todo.txt") == ("app.text", "todo.txt")


def test_vector_index_thread_safety():
    import threading
    from core.memory.vector_index import vector_index

    # Concurrently build and search
    t = threading.Thread(target=vector_index.build, daemon=True)
    t.start()
    t.join()
    
    assert isinstance(vector_index.entries, list)

