import pytest
from core.skills.classifier import classifier
from core.skills.intents import Intent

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