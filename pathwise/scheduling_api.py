from datetime import UTC
from typing import Annotated

from fastapi import APIRouter, Form
from sqlalchemy import delete
from sqlmodel import Session, select

from pathwise.availability import TimeInterval
from pathwise.db import ProgressStatus, SavedStudySession, TopicProgress
from pathwise.dependencies import CalendarWindow, DatabaseSession
from pathwise.recommendations import Energy
from pathwise.scheduling import StudySession, plan_study_sessions


router = APIRouter(tags=["scheduling"])


def build_schedule(
    calendar: tuple[TimeInterval, list[TimeInterval]],
    energy: Energy,
    session: Session,
) -> list[StudySession]:
    window, busy = calendar
    completed_query = select(TopicProgress.topic_id).where(
        TopicProgress.status == ProgressStatus.COMPLETED
    )
    completed_ids = set(session.exec(completed_query).all())
    return plan_study_sessions(window, busy, completed_ids, energy=energy)


@router.post("/schedule")
def generate_schedule(
    calendar: CalendarWindow,
    energy: Annotated[Energy, Form()],
    session: DatabaseSession,
) -> list[StudySession]:
    return build_schedule(calendar, energy, session)


@router.put("/schedule")
def save_schedule(
    calendar: CalendarWindow,
    energy: Annotated[Energy, Form()],
    session: DatabaseSession,
) -> list[StudySession]:
    plan = build_schedule(calendar, energy, session)
    session.exec(delete(SavedStudySession))
    session.add_all(
        [
            SavedStudySession(
                topic_id=item.topic_id,
                start_utc=item.interval.start.replace(tzinfo=None),
                end_utc=item.interval.end.replace(tzinfo=None),
            )
            for item in plan
        ]
    )
    session.commit()
    return plan


@router.get("/schedule")
def read_saved_schedule(session: DatabaseSession) -> list[StudySession]:
    statement = select(SavedStudySession).order_by(SavedStudySession.start_utc)
    rows = session.exec(statement).all()
    return [
        StudySession(
            row.topic_id,
            TimeInterval(
                row.start_utc.replace(tzinfo=UTC),
                row.end_utc.replace(tzinfo=UTC),
            ),
        )
        for row in rows
    ]