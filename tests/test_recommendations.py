import pytest

from pathwise import recommendations
from pathwise.recommendations import Energy, recommend_topics


@pytest.mark.parametrize(
    ("available_minutes", "expected"),
    [
        (0, []),
        (14, []),
        (15, ["js.variables"]),
        (20, ["js.variables", "dsa.arrays"]),
    ],
)
def test_recommendations_apply_the_time_limit(
    available_minutes: int, expected: list[str]
) -> None:
    ranked = recommend_topics(set(), available_minutes=available_minutes, energy="high")

    assert [topic.topic_id for topic in ranked] == expected


@pytest.mark.parametrize(
    ("energy", "expected"),
    [
        ("low", ["js.variables", "ml.train-test-split", "dsa.binary-search"]),
        ("high", ["dsa.binary-search", "js.variables", "ml.train-test-split"]),
    ],
)
def test_completed_progress_unlocks_topics_and_energy_changes_rank(
    energy: Energy, expected: list[str]
) -> None:
    ranked = recommend_topics({"dsa.arrays"}, available_minutes=35, energy=energy)

    assert [topic.topic_id for topic in ranked] == expected


def test_equal_difficulty_and_duration_are_sorted_by_topic_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(recommendations, "TOPICS", recommendations.TOPICS[::-1])
    ranked = recommend_topics(
        {"dsa.arrays", "ml.train-test-split"},
        available_minutes=35,
        energy="high",
    )

    assert [topic.topic_id for topic in ranked] == [
        "dsa.binary-search",
        "ml.accuracy",
        "js.variables",
    ]


def test_negative_available_minutes_are_rejected() -> None:
    with pytest.raises(ValueError, match="available_minutes"):
        recommend_topics(set(), available_minutes=-1, energy="low")