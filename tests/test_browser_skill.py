import pytest
from unittest.mock import patch

from core.router import handle_request
from core.skills.browser import browser_skill
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.ai.context import context


def test_open_google_website():
    assert classifier.classify("Open Google") == Intent.BROWSER

    with patch("webbrowser.open") as mock_open:
        handled, response = handle_request("Open Google")
        assert handled is True
        assert "Opening Google" in response
        mock_open.assert_called_once_with("https://google.com")
        assert context.get_last_action_target() == "google"


def test_open_youtube_website():
    assert classifier.classify("Go to YouTube") == Intent.BROWSER

    with patch("webbrowser.open") as mock_open:
        handled, response = handle_request("Go to YouTube")
        assert handled is True
        assert "Opening Youtube" in response
        mock_open.assert_called_once_with("https://youtube.com")


def test_close_google_tab_explicit_handling():
    assert classifier.classify("Close Google") == Intent.BROWSER
    assert classifier.classify("Close the Google tab") == Intent.BROWSER

    with patch.object(browser_skill, "_close_browser_tab", return_value=True) as mock_close:
        handled, response = handle_request("Close Google")
        assert handled is True
        assert "Closed Google." in response
        mock_close.assert_called_once_with(site_name="google")

    with patch.object(browser_skill, "_close_browser_tab", return_value=True) as mock_close:
        handled2, response2 = handle_request("Close the Google tab")
        assert handled2 is True
        assert "Closed Google." in response2
        mock_close.assert_called_once_with(site_name="google")


def test_close_generic_tab_explicit_guidance():
    assert classifier.classify("Close the tab") == Intent.BROWSER
    assert classifier.classify("Close this tab") == Intent.BROWSER

    with patch.object(browser_skill, "_close_browser_tab", return_value=True) as mock_close:
        handled, response = handle_request("Close the tab")
        assert handled is True
        assert "Closed the tab." in response
        mock_close.assert_called_once_with()


def test_google_search_skill():
    with patch("webbrowser.open") as mock_open:
        handled, response = handle_request("search Python tutorials")
        assert handled is True
        assert "Searching Google for Python tutorials" in response
        mock_open.assert_called_once()