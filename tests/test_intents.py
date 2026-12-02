import pytest
from core.skills.intents import Intent

def test_intents_enum():
    assert Intent.FILESYSTEM.value == "filesystem"
    assert Intent.LAUNCHER.value == "launcher"