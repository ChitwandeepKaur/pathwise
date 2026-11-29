from collections.abc import Iterator
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.dialects.sqlite import insert
from sqlmodel import Session

from pathwise.catalog import PREREQUISITES_BY_TOPIC
from pathwise.db import ProgressStatus, TopicProgress


router = APIRouter(prefix="/progress", tags=["progress"])


class ProgressUpdate(BaseModel):
    status: ProgressStatus


class ProgressRead(BaseModel):
    topic_id: str
    status: ProgressStatus | Literal["not_started"]


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.db_engine) as session:
        yield session


DatabaseSession = Annotated[Session, Depends(get_session)]


def require_known_topic(topic_id: str) -> None:
    if topic_id not in PREREQUISITES_BY_TOPIC:
        raise HTTPException(status_code=404, detail="Topic not found")


@router.get("/{topic_id}")
def read_progress(topic_id: str, session: DatabaseSession) -> ProgressRead:
    require_known_topic(topic_id)
    progress = session.get(TopicProgress, topic_id)
    status = progress.status if progress is not None else "not_started"
    return ProgressRead(topic_id=topic_id, status=status)


@router.put("/{topic_id}")
def update_progress(
    topic_id: str, update: ProgressUpdate, session: DatabaseSession
) -> ProgressRead:
    require_known_topic(topic_id)
    statement = insert(TopicProgress).values(topic_id=topic_id, status=update.status)
    statement = statement.on_conflict_do_update(
        index_elements=["topic_id"],
        set_={"status": statement.excluded.status},
    )
    session.exec(statement)
    session.commit()
    return ProgressRead(topic_id=topic_id, status=update.status)