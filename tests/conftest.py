import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("GEMINI_API_KEY", "test-key")

import main  # noqa: E402

from fastapi.testclient import TestClient


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def mock_gemini(monkeypatch):
    class FakeInteraction:
        output_text = "Mocked Gemini reply."

    class FakeInteractions:
        def create(self, **kwargs):
            return FakeInteraction()

    fake_client = type("FakeClient", (), {})()
    fake_client.interactions = FakeInteractions()
    monkeypatch.setattr(main, "client", fake_client)
    return fake_client
