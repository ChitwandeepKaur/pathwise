from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from pathwise.availability import TimeInterval, free_intervals
from pathwise.calendar_import import parse_busy_intervals


PHOENIX = ZoneInfo("America/Phoenix")


def calendar_bytes(*events: str) -> bytes:
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Pathwise//Tests//EN"]
    for index, event in enumerate(events):
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:event-{index}@pathwise.test",
                "DTSTAMP:20260101T000000Z",
                *event.splitlines(),
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    return ("\r\n".join(lines) + "\r\n").encode("utf-8")


def at(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 1, day, hour, minute, tzinfo=UTC)


def test_imported_events_block_study_time() -> None:
    content = calendar_bytes(
        "DTSTART:20260101T160000Z\nDTEND:20260101T163000Z",
        "DTSTART;TZID=America/Phoenix:20260101T100000\n"
        "DTEND;TZID=America/Phoenix:20260101T103000",
    )

    busy = parse_busy_intervals(content, calendar_timezone=UTC)

    assert busy == [
        TimeInterval(at(1, 16), at(1, 16, 30)),
        TimeInterval(at(1, 17), at(1, 17, 30)),
    ]
    assert free_intervals(TimeInterval(at(1, 16), at(1, 18)), busy) == [
        TimeInterval(at(1, 16, 30), at(1, 17)),
        TimeInterval(at(1, 17, 30), at(1, 18)),
    ]


def test_floating_and_all_day_events_use_the_calendar_timezone() -> None:
    content = calendar_bytes(
        "DTSTART:20260101T090000\nDTEND:20260101T093000",
        "DTSTART;VALUE=DATE:20260102",
    )

    assert parse_busy_intervals(content, calendar_timezone=PHOENIX) == [
        TimeInterval(at(1, 16), at(1, 16, 30)),
        TimeInterval(at(2, 7), at(3, 7)),
    ]


def test_transparent_cancelled_and_zero_length_events_leave_time_free() -> None:
    bounds = "DTSTART:20260101T160000Z\nDTEND:20260101T163000Z"
    content = calendar_bytes(
        bounds + "\nTRANSP:TRANSPARENT",
        bounds + "\nSTATUS:CANCELLED",
        "DTSTART:20260101T160000Z",
    )

    assert parse_busy_intervals(content, calendar_timezone=UTC) == []


@pytest.mark.parametrize(
    ("event", "message"),
    [
        (
            "DTSTART:20260101T160000Z\nDTEND:20260101T163000Z\nRRULE:FREQ=WEEKLY",
            "Recurring busy events",
        ),
        ("DTSTART:20260101T160000Z\nDURATION:PT30M", "explicit DTEND"),
        ("DTSTART:20260101T160000Z\nDTEND:20260101T150000Z", "after its start"),
        (
            "DTSTART;TZID=Unknown/Zone:20260101T090000\n"
            "DTEND;TZID=Unknown/Zone:20260101T093000",
            "Unknown event timezone",
        ),
    ],
)
def test_unsupported_or_invalid_events_raise_an_error(event: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parse_busy_intervals(calendar_bytes(event), calendar_timezone=UTC)


def test_invalid_calendar_raises_an_error() -> None:
    with pytest.raises(ValueError, match="Invalid .ics calendar"):
        parse_busy_intervals(b"plain text", calendar_timezone=UTC)