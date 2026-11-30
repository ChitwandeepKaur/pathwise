from typing import Annotated

from fastapi import APIRouter, Query
from sqlmodel import select

from pathwise.catalog import Topic
from pathwise.db import ProgressStatus, TopicProgress
from pathwise.dependencies import DatabaseSession
from pathwise.recommendations import Energy, recommend_topics


router = APIRouter(tags=["recommendations"])


@router.get("/recommendations")
def read_recommendations(
    available_minutes: Annotated[int, Query(ge=0)],
    energy: Energy,
    session: DatabaseSession,
) -> list[Topic]:
    completed_query = select(TopicProgress.topic_id).where(
        TopicProgress.status == ProgressStatus.COMPLETED
    )
    completed_ids = set(session.exec(completed_query).all())
    return recommend_topics(
        completed_ids,
        available_minutes=available_minutes,
        energy=energy,
    )