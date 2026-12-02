"""
Tests for Opening Local Files and Intent Classification
"""

from unittest.mock import patch
from pathlib import Path

from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.filesystem.manager import filesystem_manager


def test_open_file_classification():
    assert classifier.classify("open hello.text") == Intent.FILESYSTEM
    assert classifier.classify("open hello.txt") == Intent.FILESYSTEM
    assert classifier.classify("open report.pdf") == Intent.FILESYSTEM
    assert classifier.classify("open Chrome") == Intent.LAUNCHER
    assert classifier.classify("open desktop") == Intent.FILESYSTEM

    # Negative cases: Non-open commands containing filenames must NOT be classified as FILESYSTEM
    assert classifier.classify("what is hello.txt") != Intent.FILESYSTEM
    assert classifier.classify("tell me about report.pdf") != Intent.FILESYSTEM


def test_open_file_resolution():
    fake_path = Path("C:/Users/test/Desktop/hello.text")

    with patch.object(filesystem_manager, "_find_in_folders", return_value=fake_path) as mock_find:
        with patch("os.startfile") as mock_startfile:
            res = filesystem_manager.handle("open hello.text")

            mock_find.assert_called_once_with("hello.text")
            mock_startfile.assert_called_once_with(fake_path)
            assert res == "Opening hello.text."


def test_open_file_whitespace_normalization():
    # Test that _find_in_folders matches physical files like "hello .text"
    path = filesystem_manager._find_in_folders("hello.text")
    assert path is not None
    assert "hello" in path.name.lower()


def test_open_file_not_found():
    with patch.object(filesystem_manager, "_find_in_folders", return_value=None):
        res = filesystem_manager.handle("open non_existent.text")
        assert "Could not find" in res
