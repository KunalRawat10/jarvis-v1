import pytest
from core.skills.classifier import classifier
from core.skills.intents import Intent

def test_classifier_examples():
    assert classifier.classify("Open Chrome") == Intent.LAUNCHER
    assert classifier.classify("Calculate 25 * 42") == Intent.CALCULATOR
    assert classifier.classify("Rename folder") == Intent.FILESYSTEM
    assert classifier.classify("Who am I?") == Intent.MEMORY