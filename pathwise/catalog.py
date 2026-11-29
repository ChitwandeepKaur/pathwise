from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

from pathwise.prerequisites import validate_prerequisite_graph


@dataclass(frozen=True)
class Topic:
    topic_id: str
    title: str
    track: Literal["DSA", "JavaScript", "AI/ML"]
    duration_minutes: int
    difficulty: Literal["beginner", "intermediate"]
    prerequisite_ids: tuple[str, ...]
    resource_url: str
    exercise: str


TOPICS = (
    Topic(
        topic_id="dsa.arrays",
        title="Arrays and Lists",
        track="DSA",
        duration_minutes=20,
        difficulty="beginner",
        prerequisite_ids=(),
        resource_url="https://docs.python.org/3/tutorial/datastructures.html",
        exercise="Write a function that reverses a list in place.",
    ),
    Topic(
        topic_id="dsa.binary-search",
        title="Binary Search",
        track="DSA",
        duration_minutes=35,
        difficulty="intermediate",
        prerequisite_ids=("dsa.arrays",),
        resource_url="https://docs.python.org/3/library/bisect.html",
        exercise="Return the index of a target in a sorted list, or -1 if absent.",
    ),
    Topic(
        topic_id="js.variables",
        title="JavaScript Variables",
        track="JavaScript",
        duration_minutes=15,
        difficulty="beginner",
        prerequisite_ids=(),
        resource_url="https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Grammar_and_types",
        exercise="Declare a fixed tax rate with const and update a running total with let.",
    ),
    Topic(
        topic_id="js.arrays",
        title="JavaScript Arrays",
        track="JavaScript",
        duration_minutes=30,
        difficulty="intermediate",
        prerequisite_ids=("js.variables",),
        resource_url="https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Indexed_collections",
        exercise="Filter an array of prices and apply a discount to the results with map.",
    ),
    Topic(
        topic_id="ml.train-test-split",
        title="Train and Test Splits",
        track="AI/ML",
        duration_minutes=25,
        difficulty="beginner",
        prerequisite_ids=(),
        resource_url=(
            "https://scikit-learn.org/stable/modules/generated/"
            "sklearn.model_selection.train_test_split.html"
        ),
        exercise="Split 20 labeled examples into 16 training and 4 test examples.",
    ),
    Topic(
        topic_id="ml.accuracy",
        title="Classification Accuracy",
        track="AI/ML",
        duration_minutes=35,
        difficulty="intermediate",
        prerequisite_ids=("ml.train-test-split",),
        resource_url=(
            "https://scikit-learn.org/stable/modules/generated/"
            "sklearn.metrics.accuracy_score.html"
        ),
        exercise="Calculate accuracy from five predictions and their true labels.",
    ),
)

# Build and validate a read-only lookup of topic prerequisites.
def build_prerequisite_index(topics: tuple[Topic, ...]) -> dict[str, tuple[str, ...]]:
    index: dict[str, tuple[str, ...]] = {}
    for topic in topics:
        if topic.topic_id in index:
            raise ValueError(f"Duplicate topic ID {topic.topic_id!r}")
        index[topic.topic_id] = topic.prerequisite_ids

    validate_prerequisite_graph(index)
    return index


PREREQUISITES_BY_TOPIC: Mapping[str, tuple[str, ...]] = MappingProxyType(
    build_prerequisite_index(TOPICS)
)