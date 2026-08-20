import pytest
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.ai.context import context


def test_classifier_examples():
    assert classifier.classify("Open Chrome") == Intent.LAUNCHER
    assert classifier.classify("Calculate 25 * 42") == Intent.CALCULATOR
    assert classifier.classify("Rename folder") == Intent.FILESYSTEM
    assert classifier.classify("Who am I?") == Intent.MEMORY


def test_target_category_routing():
    # Desktop apps -> LAUNCHER
    assert classifier.classify("Open Chrome") == Intent.LAUNCHER
    assert classifier.classify("Open Notepad") == Intent.LAUNCHER
    assert classifier.classify("Open Calculator") == Intent.LAUNCHER

    # Web targets -> BROWSER
    assert classifier.classify("Open Google") == Intent.BROWSER
    assert classifier.classify("Go to Google") == Intent.BROWSER
    assert classifier.classify("Open YouTube") == Intent.BROWSER
    assert classifier.classify("Open Gmail") == Intent.BROWSER

    # Close Application -> LAUNCHER
    assert classifier.classify("Close Chrome") == Intent.LAUNCHER
    assert classifier.classify("Kill Notepad") == Intent.LAUNCHER
    assert classifier.classify("Close Calculator") == Intent.LAUNCHER

    # Close Website / Tab -> BROWSER
    assert classifier.classify("Close Google") == Intent.BROWSER
    assert classifier.classify("Close the Google tab") == Intent.BROWSER
    assert classifier.classify("Close YouTube") == Intent.BROWSER
    assert classifier.classify("Close the tab") == Intent.BROWSER
    assert classifier.classify("Close this tab") == Intent.BROWSER

    # Notes -> NOTES
    assert classifier.classify("Create a note.") == Intent.NOTES
    assert classifier.classify("Create a note") == Intent.NOTES
    assert classifier.classify("Create test 3.text") == Intent.NOTES
    assert classifier.classify("Create a note called test") == Intent.NOTES
    assert classifier.classify("Create note named test") == Intent.NOTES
    assert classifier.classify("Make a note called test") == Intent.NOTES
    assert classifier.classify("Write my name inside it") == Intent.NOTES
    assert classifier.classify("Write my name on it.") == Intent.NOTES
    assert classifier.classify("Add items to it") == Intent.NOTES
    assert classifier.classify("Open the note") == Intent.NOTES
    assert classifier.classify("Open test note") == Intent.NOTES
    assert classifier.classify("Open the test note") == Intent.NOTES
    assert classifier.classify("Read note test") == Intent.NOTES
    assert classifier.classify("What is inside test note") == Intent.NOTES

    # Memory Queries -> MEMORY
    assert classifier.classify("What is my dog's name?") == Intent.MEMORY
    assert classifier.classify("What's my dog's name?") == Intent.MEMORY
    assert classifier.classify("Do you remember my dog?") == Intent.MEMORY
    assert classifier.classify("What is my name?") == Intent.MEMORY
    assert classifier.classify("What's my favorite editor?") == Intent.MEMORY
    assert classifier.classify("What is my favorite programming language?") == Intent.MEMORY
    assert classifier.classify("What do you know about me?") == Intent.MEMORY
    assert classifier.classify("What do you remember about me?") == Intent.MEMORY
    assert classifier.classify("Do you remember what I told you about my projects?") == Intent.MEMORY
    assert classifier.classify("What have I told you about myself?") == Intent.MEMORY

    # Web Search queries -> WEB_SEARCH
    assert classifier.classify("Search Google for Python") == Intent.WEB_SEARCH
    assert classifier.classify("Search Google for the latest Nvidia news") == Intent.WEB_SEARCH
    assert classifier.classify("Search YouTube for Python tutorials") == Intent.WEB_SEARCH
    assert classifier.classify("Search the web for Python") == Intent.WEB_SEARCH
    assert classifier.classify("Look up Python") == Intent.WEB_SEARCH
    assert classifier.classify("Look up recent news about SpaceX") == Intent.WEB_SEARCH
    assert classifier.classify("Find information about SpaceX") == Intent.WEB_SEARCH

    # General knowledge -> AI
    assert classifier.classify("What is Python?") == Intent.AI
    assert classifier.classify("What is the capital of France?") == Intent.AI
    assert classifier.classify("What is quantum computing?") == Intent.AI