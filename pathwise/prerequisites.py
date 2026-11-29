# The mapping keys contain all known topic IDs. For each topic, check every
# prerequisite against the complete mapping, allowing references to topics
# listed later. An empty tuple means the topic has no prerequisites. If every
# prerequisite refers to a known topic, the function finishes and returns None.
from collections.abc import Mapping, Set

def validate_prerequisite_references(
    prerequisites_by_topic: Mapping[str, tuple[str, ...]],
) -> None:
    """Raise ValueError if a topic references an unknown prerequisite."""
    for topic_id, prerequisite_ids in prerequisites_by_topic.items():
        for prerequisite_id in prerequisite_ids:
            if prerequisite_id not in prerequisites_by_topic:
                raise ValueError(
                    f"Topic {topic_id!r} references unknown prerequisite "
                    f"{prerequisite_id!r}"
                )

# Validate all prerequisite IDs, then use depth-first search to detect cycles.
# `visiting` tracks the current path, while `checked` avoids repeated work.
def validate_prerequisite_graph(
    prerequisites_by_topic: Mapping[str, tuple[str, ...]],
) -> None:
    """Raise ValueError if a prerequisite is unknown or a cycle exists."""
    validate_prerequisite_references(prerequisites_by_topic)
    visiting: set[str] = set()
    checked: set[str] = set()

    def visit(topic_id: str) -> None:
        if topic_id in visiting:
            raise ValueError(f"Prerequisite cycle detected at {topic_id!r}")
        if topic_id in checked:
            return

        visiting.add(topic_id)
        for prerequisite_id in prerequisites_by_topic[topic_id]:
            visit(prerequisite_id)
        visiting.remove(topic_id)
        checked.add(topic_id)

    for topic_id in prerequisites_by_topic:
        visit(topic_id)

# Return unfinished topics whose prerequisites are all completed.
# Topics without prerequisites are immediately eligible.
def eligible_topic_ids(
    prerequisites_by_topic: Mapping[str, tuple[str, ...]],
    completed_topic_ids: Set[str],
) -> list[str]:
    """Return eligible unfinished topics from a validated catalog, in catalog order."""
    eligible = []
    for topic_id, prerequisite_ids in prerequisites_by_topic.items():
        if topic_id in completed_topic_ids:
            continue
        if all(prerequisite_id in completed_topic_ids for prerequisite_id in prerequisite_ids):
            eligible.append(topic_id)
    return eligible