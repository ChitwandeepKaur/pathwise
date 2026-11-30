from collections.abc import Iterator
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import Depends, File, Form, HTTPException, Request
from pydantic import AwareDatetime
from sqlmodel import Session

from pathwise.availability import TimeInterval
from pathwise.calendar_import import parse_busy_intervals


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.db_engine) as session:
        yield session


DatabaseSession = Annotated[Session, Depends(get_session)]


def get_calendar_window(
    file: Annotated[bytes, File()],
    start: Annotated[AwareDatetime, Form()],
    end: Annotated[AwareDatetime, Form()],
    calendar_timezone: Annotated[str, Form()],
) -> tuple[TimeInterval, list[TimeInterval]]:
    try:
        zone = ZoneInfo(calendar_timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Unknown calendar timezone") from exc

    try:
        window = TimeInterval(start, end)
        busy = parse_busy_intervals(file, calendar_timezone=zone)
    except (ValueError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return window, busy


CalendarWindow = Annotated[
    tuple[TimeInterval, list[TimeInterval]], Depends(get_calendar_window)
]