import pytest
from core.ai.mock_provider import mock_provider

def test_mock_provider():
    res = mock_provider.chat("Hello")
    assert isinstance(res, str)