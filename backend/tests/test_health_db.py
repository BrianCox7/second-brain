from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

import app.main as main_module
from app.main import app


def test_health_db_endpoint_when_database_is_available(monkeypatch) -> None:
    monkeypatch.setattr(main_module, "check_database_connection", lambda: True)
    client = TestClient(app)

    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_db_endpoint_when_database_is_unavailable(monkeypatch) -> None:
    def raise_error() -> None:
        raise SQLAlchemyError("database unavailable")

    monkeypatch.setattr(main_module, "check_database_connection", raise_error)
    client = TestClient(app)

    response = client.get("/health/db")

    assert response.status_code == 503
    assert response.json() == {"status": "error"}
