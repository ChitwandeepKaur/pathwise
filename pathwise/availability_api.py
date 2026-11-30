from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, File, Form, HTTPException
from pydantic import AwareDatetime, BaseModel

from pathwise.availability import TimeInterval, free_intervals
from pathwise.calendar_import import parse_busy_intervals


router = APIRouter(tags=["availability"])


class AvailabilityRead(BaseModel):
    free_intervals: list[TimeInterval]
    total_free_minutes: int


@router.post("/availability")
def read_availability(
    file: Annotated[bytes, File()],
    start: Annotated[AwareDatetime, Form()],
    end: Annotated[AwareDatetime, Form()],
    calendar_timezone: Annotated[str, Form()],
) -> AvailabilityRead:
    try:
        zone = ZoneInfo(calendar_timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Unknown calendar timezone") from exc

    try:
        window = TimeInterval(start, end)
        busy = parse_busy_intervals(file, calendar_timezone=zone)
    except (ValueError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    gaps = free_intervals(window, busy)
    return AvailabilityRead(
        free_intervals=gaps,
        total_free_minutes=sum(gap.duration_minutes for gap in gaps),
    )