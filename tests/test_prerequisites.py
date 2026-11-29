import pytest

from pathwise.prerequisites import (
    eligible_topic_ids,
    validate_prerequisite_graph,
    validate_prerequisite_references,
)


def test_empty_catalog_is_valid() -> None:
    assert validate_prerequisite_references({}) is None


def test_prerequisite_can_appear_later_in_catalog() -> None:
    catalog = {
        "dsa.binary-search": ("dsa.arrays",),
        "dsa.arrays": (),
    }

    assert validate_prerequisite_references(catalog) is None


def test_unknown_prerequisite_reports_both_topic_ids() -> None:
    catalog = {
        "dsa.binary-search": ("dsa.arays",),
        "dsa.arrays": (),
    }

    with pytest.raises(ValueError) as exc_info:
        validate_prerequisite_references(catalog)

    message = str(exc_info.value)
    assert "dsa.binary-search" in message
    assert "dsa.arays" in message

def test_shared_prerequisite_is_valid() -> None:
    catalog = {
        "dsa.graphs": ("dsa.bfs", "dsa.dfs"),
        "dsa.bfs": ("dsa.arrays",),
        "dsa.dfs": ("dsa.arrays",),
        "dsa.arrays": (),
    }

    assert validate_prerequisite_graph(catalog) is None


def test_topic_cannot_require_itself() -> None:
    catalog = {"dsa.arrays": ("dsa.arrays",)}

    with pytest.raises(ValueError, match="Prerequisite cycle"):
        validate_prerequisite_graph(catalog)


def test_cycle_in_separate_part_of_catalog_is_rejected() -> None:
    catalog = {
        "js.variables": (),
        "dsa.a": ("dsa.b",),
        "dsa.b": ("dsa.c",),
        "dsa.c": ("dsa.a",),
    }

    with pytest.raises(ValueError, match="Prerequisite cycle"):
        validate_prerequisite_graph(catalog)


def test_unknown_references_are_reported_before_cycles() -> None:
    catalog = {
        "dsa.arrays": ("dsa.arrays",),
        "dsa.binary-search": ("dsa.arays",),
    }

    with pytest.raises(ValueError, match="unknown prerequisite"):
        validate_prerequisite_graph(catalog)

@pytest.mark.parametrize(
    ("completed_topic_ids", "expected"),
    [
        (set(), ["ml.python", "ml.probability"]),
        ({"ml.python"}, ["ml.probability"]),
        ({"ml.python", "ml.probability"}, ["ml.model-evaluation"]),
        ({"ml.python", "ml.probability", "ml.model-evaluation"}, []),
    ],
    ids=["no-progress", "one-prerequisite", "both-prerequisites", "all-completed"],
)
def test_eligible_topics_follow_completed_progress(
    completed_topic_ids: set[str],
    expected: list[str],
) -> None:
    catalog = {
        "ml.model-evaluation": ("ml.python", "ml.probability"),
        "ml.python": (),
        "ml.probability": (),
    }

    assert eligible_topic_ids(catalog, completed_topic_ids) == expected


def test_empty_catalog_has_no_eligible_topics() -> None:
    assert eligible_topic_ids({}, set()) == []