import pytest
from unittest.mock import patch
from core.router import handle_request

def test_router_handle_request():
    with patch("subprocess.Popen"), patch("webbrowser.open"):
        handled, response = handle_request("Calculate 12 + 5")
        assert handled is True
        assert response == "The answer is 17."