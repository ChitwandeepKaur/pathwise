from collections.abc import Set
from typing import Literal

from pathwise.catalog import PREREQUISITES_BY_TOPIC, TOPICS, Topic
from pathwise.prerequisites import eligible_topic_ids


Energy = Literal["low", "high"]


def recommend_topics(
    completed_topic_ids: Set[str],
    *,
    available_minutes: int,
    energy: Energy,
) -> list[Topic]:
    """Return eligible topics that individually fit the time budget, ranked."""
    if available_minutes < 0:
        raise ValueError("available_minutes must be non-negative")

    eligible_ids = set(eligible_topic_ids(PREREQUISITES_BY_TOPIC, completed_topic_ids))
    candidates = [
        topic
        for topic in TOPICS
        if topic.topic_id in eligible_ids and topic.duration_minutes <= available_minutes
    ]
    preferred_difficulty = "beginner" if energy == "low" else "intermediate"

    return sorted(
        candidates,
        key=lambda topic: (
            topic.difficulty != preferred_difficulty,
            topic.duration_minutes,
            topic.topic_id,
        ),
    )