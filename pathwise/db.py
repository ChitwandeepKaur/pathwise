from enum import StrEnum

from sqlalchemy.engine import Engine
from sqlmodel import Field, SQLModel, create_engine


class ProgressStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TopicProgress(SQLModel, table=True):
    topic_id: str = Field(primary_key=True)
    status: ProgressStatus


def create_db_engine(database_url: str = "sqlite:///pathwise.db") -> Engine:
    return create_engine(database_url, connect_args={"check_same_thread": False})


def init_db(engine: Engine) -> None:
    SQLModel.metadata.create_all(engine)