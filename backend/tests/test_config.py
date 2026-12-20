import pytest
from pydantic import ValidationError

from app.config import get_settings


def test_settings_load_required_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "")

    with pytest.raises(ValidationError):
        get_settings()


def test_settings_reads_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://user:pass@127.0.0.1:5432/second_brain_test"
    )

    settings = get_settings()

    assert settings.database_url.endswith("/second_brain_test")
