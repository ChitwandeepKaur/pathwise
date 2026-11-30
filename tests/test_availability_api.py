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
        b"DTSTART:20260101T093000",
        b"DTEND:20260101T100000",
        b"END:VEVENT",
        b"END:VCALENDAR",
        b"",
    ]
)
WINDOW_FORM = {
    "start": "2026-01-01T09:00:00-07:00",
    "end": "2026-01-01T11:00:00-07:00",
    "calendar_timezone": "America/Phoenix",
}


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    database_url = f"sqlite:///{tmp_path / 'availability.db'}"
    with TestClient(create_app(database_url)) as test_client:
        yield test_client


def test_calendar_upload_returns_free_intervals(client: TestClient) -> None:
    response = client.post(
        "/availability",
        data=WINDOW_FORM,
        files={"file": ("calendar.ics", CALENDAR, "text/calendar")},
    )

    assert response.status_code == 200
    assert response.json() == {
        "free_intervals": [
            {"start": "2026-01-01T16:00:00Z", "end": "2026-01-01T16:30:00Z"},
            {"start": "2026-01-01T17:00:00Z", "end": "2026-01-01T18:00:00Z"},
        ],
        "total_free_minutes": 90,
    }


def test_invalid_calendar_returns_422(client: TestClient) -> None:
    response = client.post(
        "/availability",
        data=WINDOW_FORM,
        files={"file": ("calendar.ics", b"plain text", "text/calendar")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid .ics calendar"


@pytest.mark.parametrize(
    "overrides",
    [
        {"calendar_timezone": "Unknown/Zone"},
        {"end": "2026-01-01T08:00:00-07:00"},
        {"start": "2026-01-01T09:00:00"},
    ],
)
def test_invalid_window_fields_return_422(
    client: TestClient, overrides: dict[str, str]
) -> None:
    response = client.post(
        "/availability",
        data={**WINDOW_FORM, **overrides},
        files={"file": ("calendar.ics", CALENDAR, "text/calendar")},
    )

    assert response.status_code == 422