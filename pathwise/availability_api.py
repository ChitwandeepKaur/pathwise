from fastapi import APIRouter
from pydantic import BaseModel

from pathwise.availability import TimeInterval, free_intervals
from pathwise.dependencies import CalendarWindow


router = APIRouter(tags=["availability"])


class AvailabilityRead(BaseModel):
    free_intervals: list[TimeInterval]
    total_free_minutes: int


@router.post("/availability")
def read_availability(calendar: CalendarWindow) -> AvailabilityRead:
    window, busy = calendar
    gaps = free_intervals(window, busy)
    return AvailabilityRead(
        free_intervals=gaps,
        total_free_minutes=sum(gap.duration_minutes for gap in gaps),
    )