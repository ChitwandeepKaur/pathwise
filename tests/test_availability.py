from datetime import UTC, datetime, timedelta, timezone

import pytest

from pathwise.availability import TimeInterval, free_intervals


def at(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 1, 1, hour, minute, tzinfo=UTC)


def test_no_events_leaves_the_whole_window_free() -> None:
    window = TimeInterval(at(9), at(12))

    assert free_intervals(window, []) == [window]
    assert window.duration_minutes == 180


def test_overlapping_and_touching_events_do_not_create_false_gaps() -> None:
    window = TimeInterval(at(9), at(12))
    busy = [
        TimeInterval(at(10, 30), at(11)),
        TimeInterval(at(9, 30), at(10)),
        TimeInterval(at(9, 45), at(10, 30)),
        TimeInterval(at(9, 40), at(9, 50)),
    ]

    assert free_intervals(window, busy) == [
        TimeInterval(at(9), at(9, 30)),
        TimeInterval(at(11), at(12)),
    ]


def test_events_are_clipped_to_the_study_window() -> None:
    window = TimeInterval(at(9), at(12))
    busy = [
        TimeInterval(at(7), at(8)),
        TimeInterval(at(8, 30), at(9, 30)),
        TimeInterval(at(11, 30), at(13)),
        TimeInterval(at(14), at(15)),
    ]

    assert free_intervals(window, busy) == [TimeInterval(at(9, 30), at(11, 30))]


def test_fully_booked_window_has_no_gaps() -> None:
    window = TimeInterval(at(9), at(12))

    assert free_intervals(window, [TimeInterval(at(8), at(13))]) == []


def test_interval_normalizes_offsets_and_counts_only_whole_minutes() -> None:
    local = timezone(timedelta(hours=-7))
    interval = TimeInterval(
        datetime(2026, 1, 1, 2, 0, tzinfo=local),
        datetime(2026, 1, 1, 2, 15, 59, tzinfo=local),
    )

    assert interval.start == at(9)
    assert interval.start.tzinfo is UTC
    assert interval.duration_minutes == 15


@pytest.mark.parametrize("end", [at(9), at(8)])
def test_interval_requires_end_after_start(end: datetime) -> None:
    with pytest.raises(ValueError, match="after its start"):
        TimeInterval(at(9), end)


def test_interval_requires_timezone_aware_datetimes() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        TimeInterval(at(9).replace(tzinfo=None), at(10))