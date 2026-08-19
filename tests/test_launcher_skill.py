import pytest
from unittest.mock import patch
from core.router import handle_request

def test_launcher_skill_routing():
    with patch("subprocess.Popen"), patch("webbrowser.open"):
        handled, response = handle_request("Open Calculator")
        assert handled is True