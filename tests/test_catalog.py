from dataclasses import replace

import pytest

from pathwise.catalog import PREREQUISITES_BY_TOPIC, TOPICS, build_prerequisite_index
from pathwise.prerequisites import eligible_topic_ids


def test_catalog_has_one_starting_topic_per_track() -> None:
    assert {topic.track for topic in TOPICS} == {"DSA", "JavaScript", "AI/ML"}
    assert eligible_topic_ids(PREREQUISITES_BY_TOPIC, set()) == [
        "dsa.arrays",
        "js.variables",
        "ml.train-test-split",
    ]


def test_completing_arrays_unlocks_binary_search() -> None:
    assert eligible_topic_ids(PREREQUISITES_BY_TOPIC, {"dsa.arrays"}) == [
        "dsa.binary-search",
        "js.variables",
        "ml.train-test-split",
    ]


def test_index_rejects_duplicate_topic_ids() -> None:
    topic = TOPICS[0]

    with pytest.raises(ValueError, match="Duplicate topic ID"):
        build_prerequisite_index((topic, topic))


def test_index_rejects_unknown_prerequisite_ids() -> None:
    topic = replace(TOPICS[0], prerequisite_ids=("dsa.unknown",))

    with pytest.raises(ValueError, match="unknown prerequisite"):
        build_prerequisite_index((topic,))