from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pathwise.main import create_app


CALENDAR = b"\r\n".join(
    [
        b"BEGIN:VCALENDAR",
        b"VERSION:2.0",
        b"PRODID:-//Pathwise//Tests//EN",
        b"BEGIN:VEVENT",
        b"UID:busy@pathwise.test",
        b"DTSTAMP:20260101T000000Z",
        b"DTSTART:20260101T091500Z",
        b"DTEND:20260101T093000Z",
        b"END:VEVENT",
        b"END:VCALENDAR",
        b"",
    ]
)
SCHEDULE_FORM = {
    "start": "2026-01-01T09:00:00Z",
    "end": "2026-01-01T10:05:00Z",
    "calendar_timezone": "UTC",
    "energy": "high",
}


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    database_url = f"sqlite:///{tmp_path / 'schedule.db'}"
    with TestClient(create_app(database_url)) as test_client:
        yield test_client


def test_schedule_uses_saved_progress_and_avoids_calendar_events(
    client: TestClient,
) -> None:
    progress = client.put("/progress/dsa.arrays", json={"status": "completed"})
    assert progress.status_code == 200

    response = client.post(
        "/schedule",
        data=SCHEDULE_FORM,
        files={"file": ("calendar.ics", CALENDAR, "text/calendar")},
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "topic_id": "js.variables",
            "interval": {
                "start": "2026-01-01T09:00:00Z",
                "end": "2026-01-01T09:15:00Z",
            },
        },
        {
            "topic_id": "dsa.binary-search",
            "interval": {
                "start": "2026-01-01T09:30:00Z",
                "end": "2026-01-01T10:05:00Z",
            },
        },
    ]

def test_saved_schedule_survives_restart(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'saved-schedule.db'}"
    files = {"file": ("calendar.ics", CALENDAR, "text/calendar")}
    local_window = {
        **SCHEDULE_FORM,
        "start": "2026-01-01T02:00:00-07:00",
        "end": "2026-01-01T03:05:00-07:00",
    }

    with TestClient(create_app(database_url)) as client:
        preview = client.post("/schedule", data=local_window, files=files)
        assert preview.status_code == 200
        assert preview.json()

        before_save = client.get("/schedule")
        assert before_save.status_code == 200
        assert before_save.json() == []

        saved = client.put("/schedule", data=local_window, files=files)
        assert saved.status_code == 200
        assert saved.json() == preview.json()

    with TestClient(create_app(database_url)) as restarted_client:
        response = restarted_client.get("/schedule")

    assert response.status_code == 200
    assert response.json() == saved.json()


def test_saving_a_new_plan_replaces_old_sessions(client: TestClient) -> None:
    files = {"file": ("calendar.ics", CALENDAR, "text/calendar")}
    original = client.put("/schedule", data=SCHEDULE_FORM, files=files)
    assert original.status_code == 200
    assert len(original.json()) == 2

    new_window = {
        **SCHEDULE_FORM,
        "start": "2026-01-01T09:30:00Z",
        "end": "2026-01-01T09:50:00Z",
    }
    replacement = client.put("/schedule", data=new_window, files=files)

    assert replacement.status_code == 200
    assert len(replacement.json()) == 1
    assert replacement.json()[0]["interval"]["start"] == "2026-01-01T09:30:00Z"
    assert client.get("/schedule").json() == replacement.json()


def test_invalid_upload_preserves_saved_plan(client: TestClient) -> None:
    saved = client.put(
        "/schedule",
        data=SCHEDULE_FORM,
        files={"file": ("calendar.ics", CALENDAR, "text/calendar")},
    )
    assert saved.status_code == 200
    assert saved.json()

    invalid = client.put(
        "/schedule",
        data=SCHEDULE_FORM,
        files={"file": ("calendar.ics", b"plain text", "text/calendar")},
    )

    assert invalid.status_code == 422
    assert client.get("/schedule").json() == saved.json()
@pytest.mark.parametrize(
    ("content", "energy"),
    [(b"plain text", "high"), (CALENDAR, "medium")],
)
def test_invalid_schedule_input_returns_422(
    client: TestClient, content: bytes, energy: str
) -> None:
    response = client.post(
        "/schedule",
        data={**SCHEDULE_FORM, "energy": energy},
        files={"file": ("calendar.ics", content, "text/calendar")},
    )

    assert response.status_code == 422