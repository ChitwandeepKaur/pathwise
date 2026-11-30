from pathlib import Path

from fastapi.testclient import TestClient

from pathwise.main import create_app


def test_dashboard_renders_tracks_and_topic_details(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'dashboard.db'}"
    with TestClient(create_app(database_url)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    for track in ("DSA", "JavaScript", "AI/ML"):
        assert f"<h2>{track}</h2>" in response.text
    assert "<h3>Arrays and Lists</h3>" in response.text
    assert "Write a function that reverses a list in place." in response.text
    assert 'data-url="/progress/dsa.arrays"' in response.text


def test_dashboard_displays_saved_progress_after_reload(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'dashboard.db'}"
    with TestClient(create_app(database_url)) as client:
        updated = client.put("/progress/dsa.arrays", json={"status": "completed"})
        response = client.get("/")

    assert updated.status_code == 200
    assert response.status_code == 200
    assert 'data-status="completed">completed</output>' in response.text
    assert 'data-status="not_started">not started</output>' in response.text