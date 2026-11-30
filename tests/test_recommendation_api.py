
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pathwise.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    database_url = f"sqlite:///{tmp_path / 'recommendations.db'}"
    with TestClient(create_app(database_url)) as test_client:
        yield test_client


def test_recommendations_reflect_saved_progress(client: TestClient) -> None:
    url = "/recommendations?available_minutes=35&energy=high"

    initial = client.get(url)
    assert initial.status_code == 200
    assert [topic["topic_id"] for topic in initial.json()] == [
        "js.variables",
        "dsa.arrays",
        "ml.train-test-split",
    ]

    started = client.put("/progress/dsa.arrays", json={"status": "in_progress"})
    assert started.status_code == 200
    still_locked = client.get(url)
    assert still_locked.status_code == 200
    assert still_locked.json() == initial.json()

    completed = client.put("/progress/dsa.arrays", json={"status": "completed"})
    assert completed.status_code == 200
    updated = client.get(url)
    assert updated.status_code == 200
    assert [topic["topic_id"] for topic in updated.json()] == [
        "dsa.binary-search",
        "js.variables",
        "ml.train-test-split",
    ]


def test_zero_minutes_returns_an_empty_list(client: TestClient) -> None:
    response = client.get("/recommendations?available_minutes=0&energy=low")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "query",
    ["available_minutes=-1&energy=low", "available_minutes=30&energy=medium"],
)
def test_invalid_recommendation_inputs_return_422(
    client: TestClient, query: str
) -> None:
    assert client.get(f"/recommendations?{query}").status_code == 422