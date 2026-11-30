from datetime import date, datetime, time, tzinfo

from icalendar import Calendar, Event

from pathwise.availability import TimeInterval


RECURRENCE_FIELDS = {"RRULE", "RDATE", "EXDATE", "EXRULE", "RECURRENCE-ID"}

# Convert supported busy calendar events into validated time intervals.
def parse_busy_intervals(
    content: bytes, *, calendar_timezone: tzinfo
) -> list[TimeInterval]:
    """Read one-off busy events from an iCalendar file."""
    try:
        calendar = Calendar.from_ical(content)
    except ValueError as exc:
        raise ValueError("Invalid .ics calendar") from exc

    if not isinstance(calendar, Calendar):
        raise ValueError("Expected a VCALENDAR component")

    intervals: list[TimeInterval] = []
    for event in calendar.events:
        if event.get("STATUS") == "CANCELLED" or event.get("TRANSP") == "TRANSPARENT":
            continue
        if RECURRENCE_FIELDS.intersection(event):
            raise ValueError("Recurring busy events require recurrence expansion")
        if "DURATION" in event:
            raise ValueError("Busy events must use an explicit DTEND instead of DURATION")

        start = event.start
        if isinstance(start, datetime) and "DTEND" not in event:
            continue

        intervals.append(
            TimeInterval(
                _event_boundary(event, "DTSTART", start, calendar_timezone),
                _event_boundary(event, "DTEND", event.end, calendar_timezone),
            )
        )

    return intervals

# Convert an event boundary into a timezone-aware datetime.
def _event_boundary(
    event: Event, field: str, value: date | datetime, calendar_timezone: tzinfo
) -> datetime:
    if not isinstance(value, datetime):
        return datetime.combine(value, time.min, tzinfo=calendar_timezone)
    if value.utcoffset() is not None:
        return value

    timezone_id = event[field].params.get("TZID")
    if timezone_id is not None:
        raise ValueError(f"Unknown event timezone {timezone_id!r}")

    return value.replace(tzinfo=calendar_timezone)