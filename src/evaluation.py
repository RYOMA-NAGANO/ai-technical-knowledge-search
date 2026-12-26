"""Evaluate retrieval results against student-verified expected chunk IDs."""

from typing import Mapping, Sequence


def hit_rate_at_k(
    golden_set: Sequence[Mapping[str, str]],
    retrieved_chunk_ids_by_question_id: Mapping[str, Sequence[str]],
    k: int,
) -> float:
    """Calculate the fraction of questions whose expected chunk is in top-k.

    Match each golden record to retrieval output by its unique ``question_id``.
    Then check whether its verified expected chunk ID is present in the first
    k results. Using question_id prevents identical question text in different
    Kafka versions from colliding. Return a value between 0 and 1 after the
    student implements and tests the metric.
    """
    # TODO: Match by question_id, then compute Hit@k from the expected chunk IDs.
    raise NotImplementedError
