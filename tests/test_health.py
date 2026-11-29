from pathlib import Path

from fastapi.testclient import TestClient

from pathwise.main import create_app


def test_health_returns_ok(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'health.db'}"
    with TestClient(create_app(database_url)) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}