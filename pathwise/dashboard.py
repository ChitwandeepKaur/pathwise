from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import select

from pathwise.catalog import TOPICS, Topic
from pathwise.db import TopicProgress
from pathwise.dependencies import DatabaseSession


router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).with_name("templates"))


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, session: DatabaseSession) -> HTMLResponse:
    topics_by_track: dict[str, list[Topic]] = {}
    for topic in TOPICS:
        topics_by_track.setdefault(topic.track, []).append(topic)

    status_by_topic = {
        row.topic_id: row.status.value for row in session.exec(select(TopicProgress))
    }

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "topics_by_track": topics_by_track,
            "status_by_topic": status_by_topic,
        },
    )