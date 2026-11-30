from datetime import UTC, datetime

from pathwise.availability import TimeInterval
from pathwise.scheduling import StudySession, plan_study_sessions


def at(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 1, 1, hour, minute, tzinfo=UTC)


def test_sessions_can_touch_busy_events_at_exact_fit_boundaries() -> None:
    window = TimeInterval(at(9), at(10))
    busy = [TimeInterval(at(9, 15), at(9, 40))]

    assert plan_study_sessions(window, busy, set(), energy="low") == [
        StudySession("js.variables", TimeInterval(at(9), at(9, 15))),
        StudySession("dsa.arrays", TimeInterval(at(9, 40), at(10))),
    ]


def test_consecutive_sessions_do_not_overlap() -> None:
    window = TimeInterval(at(9), at(10))

    assert plan_study_sessions(window, [], set(), energy="low") == [
        StudySession("js.variables", TimeInterval(at(9), at(9, 15))),
        StudySession("dsa.arrays", TimeInterval(at(9, 15), at(9, 35))),
        StudySession("ml.train-test-split", TimeInterval(at(9, 35), at(10))),
    ]


def test_ranked_topic_can_take_a_later_gap_and_leave_earlier_space() -> None:
    window = TimeInterval(at(9), at(10, 20))
    busy = [TimeInterval(at(9, 20), at(9, 30))]

    assert plan_study_sessions(window, busy, {"dsa.arrays"}, energy="high") == [
        StudySession("js.variables", TimeInterval(at(9), at(9, 15))),
        StudySession("dsa.binary-search", TimeInterval(at(9, 30), at(10, 5))),
    ]


def test_fragmented_time_does_not_fit_a_single_session() -> None:
    window = TimeInterval(at(9), at(9, 30))
    busy = [TimeInterval(at(9, 10), at(9, 20))]

    assert plan_study_sessions(window, busy, set(), energy="low") == []


def test_fully_booked_window_produces_no_sessions() -> None:
    window = TimeInterval(at(9), at(10))

    assert plan_study_sessions(window, [window], set(), energy="high") == []