from typing import Annotated

from fastapi import APIRouter, Form
from sqlmodel import select

from pathwise.db import ProgressStatus, TopicProgress
from pathwise.dependencies import CalendarWindow, DatabaseSession
from pathwise.recommendations import Energy
from pathwise.scheduling import StudySession, plan_study_sessions


router = APIRouter(tags=["scheduling"])


@router.post("/schedule")
def generate_schedule(
    calendar: CalendarWindow,
    energy: Annotated[Energy, Form()],
    session: DatabaseSession,
) -> list[StudySession]:
    window, busy = calendar
    completed_query = select(TopicProgress.topic_id).where(
        TopicProgress.status == ProgressStatus.COMPLETED
    )
    completed_ids = set(session.exec(completed_query).all())
    return plan_study_sessions(window, busy, completed_ids, energy=energy)