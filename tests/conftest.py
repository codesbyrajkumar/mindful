import pytest
from fastapi.testclient import TestClient

from backend.config import get_settings
from backend.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "MINDFUL_DATA_DIR",
        str(tmp_path / "data"),
    )

    monkeypatch.setenv(
        "MINDFUL_REPORT_DIR",
        str(tmp_path / "reports"),
    )

    monkeypatch.setenv(
        "MINDFUL_GEMINI_API_KEY",
        "test-gemini-secret",
    )

    monkeypatch.setenv(
        "MINDFUL_GROQ_API_KEY",
        "test-groq-secret",
    )

    get_settings.cache_clear()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        get_settings.cache_clear()
