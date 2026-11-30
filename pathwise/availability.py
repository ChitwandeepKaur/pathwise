from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class TimeInterval:
    """A half-open interval [start, end) stored in UTC."""

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.start.utcoffset() is None or self.end.utcoffset() is None:
            raise ValueError("Interval boundaries must be timezone-aware")

        start = self.start.astimezone(UTC)
        end = self.end.astimezone(UTC)
        if end <= start:
            raise ValueError("Interval end must be after its start")

        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)

    @property
    def duration_minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


def free_intervals(
    study_window: TimeInterval, busy_intervals: Iterable[TimeInterval]
) -> list[TimeInterval]:
    """Return the free gaps inside the study window in chronological order."""
    gaps: list[TimeInterval] = []
    cursor = study_window.start

    for busy in sorted(busy_intervals, key=lambda interval: interval.start):
        if busy.start >= study_window.end:
            break
        if busy.end <= cursor:
            continue
        if busy.start > cursor:
            gaps.append(TimeInterval(cursor, busy.start))

        cursor = min(busy.end, study_window.end)
        if cursor == study_window.end:
            break

    if cursor < study_window.end:
        gaps.append(TimeInterval(cursor, study_window.end))

    return gaps