from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pathwise.main import create_app


@pytest.fixture
def database_url(tmp_path: Path) -> str:
    return f"sqlite:///{tmp_path / 'progress.db'}"


@pytest.fixture
def client(database_url: str) -> Iterator[TestClient]:
    with TestClient(create_app(database_url)) as test_client:
        yield test_client


def test_new_topic_is_not_started(client: TestClient) -> None:
    response = client.get("/progress/dsa.arrays")

    assert response.status_code == 200
    assert response.json() == {"topic_id": "dsa.arrays", "status": "not_started"}


def test_progress_update_survives_app_restart(database_url: str) -> None:
    url = "/progress/dsa.arrays"

    with TestClient(create_app(database_url)) as client:
        started = client.put(url, json={"status": "in_progress"})
        assert started.status_code == 200
        assert started.json() == {"topic_id": "dsa.arrays", "status": "in_progress"}

        completed = client.put(url, json={"status": "completed"})
        assert completed.status_code == 200
        assert completed.json() == {"topic_id": "dsa.arrays", "status": "completed"}

        retry = client.put(url, json={"status": "completed"})
        assert retry.status_code == 200
        assert retry.json() == completed.json()

    with TestClient(create_app(database_url)) as restarted_client:
        saved = restarted_client.get(url)

    assert saved.status_code == 200
    assert saved.json() == completed.json()


@pytest.mark.parametrize("method", ["GET", "PUT"])
def test_unknown_topic_returns_404(client: TestClient, method: str) -> None:
    payload = {"status": "completed"} if method == "PUT" else None
    response = client.request(method, "/progress/dsa.unknown", json=payload)

    assert response.status_code == 404


def test_invalid_status_returns_422(client: TestClient) -> None:
    response = client.put("/progress/dsa.arrays", json={"status": "almost_done"})

    assert response.status_code == 422