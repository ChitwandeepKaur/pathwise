from collections.abc import Iterable, Set
from dataclasses import dataclass
from datetime import timedelta

from pathwise.availability import TimeInterval, free_intervals
from pathwise.recommendations import Energy, recommend_topics


@dataclass(frozen=True)
class StudySession:
    topic_id: str
    interval: TimeInterval


def plan_study_sessions(
    study_window: TimeInterval,
    busy_intervals: Iterable[TimeInterval],
    completed_topic_ids: Set[str],
    *,
    energy: Energy,
) -> list[StudySession]:
    """Place ranked topics in the earliest gaps that can fit them."""
    gaps = free_intervals(study_window, busy_intervals)
    longest_gap_minutes = max((gap.duration_minutes for gap in gaps), default=0)
    ranked_topics = recommend_topics(
        completed_topic_ids,
        available_minutes=longest_gap_minutes,
        energy=energy,
    )

    next_starts = [gap.start for gap in gaps]
    sessions: list[StudySession] = []

    for topic in ranked_topics:
        duration = timedelta(minutes=topic.duration_minutes)
        for index, gap in enumerate(gaps):
            start = next_starts[index]
            if gap.end - start < duration:
                continue

            end = start + duration
            sessions.append(StudySession(topic.topic_id, TimeInterval(start, end)))
            next_starts[index] = end
            break

    return sorted(sessions, key=lambda session: session.interval.start)