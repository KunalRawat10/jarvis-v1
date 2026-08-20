import subprocess
import pytest
from unittest.mock import patch, MagicMock
from core.router import handle_request
from core.ai.context import context
from core.skills.intents import Intent


def test_launcher_skill_routing():
    with patch("subprocess.Popen"):
        handled, response = handle_request("Open Calculator")
        assert handled is True
        assert "Opening Calculator" in response


def test_open_and_close_chrome():
    with patch("subprocess.Popen") as mock_popen:
        handled, response = handle_request("Open Chrome")
        assert handled is True
        assert "Opening Chrome" in response

    # Successful taskkill
    mock_res = MagicMock(returncode=0, stdout="SUCCESS", stderr="")
    with patch("subprocess.run", return_value=mock_res) as mock_run:
        handled, response = handle_request("Close Chrome")
        assert handled is True
        assert "Closed Chrome" in response
        mock_run.assert_called_once()
        call_cmd = mock_run.call_args[0][0]
        assert "taskkill" in call_cmd
        assert "chrome.exe" in call_cmd


def test_close_chrome_process_not_running():
    # Process not found
    mock_res = MagicMock(returncode=128, stdout="", stderr="ERROR: The process 'chrome.exe' not found.")
    with patch("subprocess.run", return_value=mock_res) as mock_run:
        handled, response = handle_request("Close Chrome")
        assert handled is True
        assert "Chrome is not currently running" in response


def test_close_chrome_taskkill_failure():
    # Permission/other error
    mock_res = MagicMock(returncode=1, stdout="", stderr="Access denied.")
    with patch("subprocess.run", return_value=mock_res) as mock_run:
        handled, response = handle_request("Close Chrome")
        assert handled is True
        assert "Could not close Chrome" in response


def test_contextual_close_app():
    context.record_skill(Intent.LAUNCHER, "launcher", "Opening Notepad.", target="notepad")
    mock_res = MagicMock(returncode=0, stdout="SUCCESS", stderr="")
    with patch("subprocess.run", return_value=mock_res) as mock_run:
        handled, response = handle_request("Close it")
        assert handled is True
        assert "Closed Notepad" in response
        mock_run.assert_called_once()