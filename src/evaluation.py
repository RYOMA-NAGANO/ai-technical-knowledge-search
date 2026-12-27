"""Evaluate retrieval results against student-verified expected answers."""

from typing import Mapping, Sequence


def check_golden_set(
    golden_set: Sequence[Mapping[str, str]], chunks: Sequence[Mapping[str, str]]
) -> None:
    """Raise ValueError if a question ID repeats or a label is not in the index.

    Without this check, a typo in a label would look like a retrieval failure.
    """
    if not golden_set:
        raise ValueError("The golden set is empty")

    chunks_by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    seen_ids = set()
    for item in golden_set:
        question_id = item["question_id"]
        if question_id in seen_ids:
            raise ValueError(f"Duplicate question_id: {question_id}")
        seen_ids.add(question_id)

        chunk = chunks_by_id.get(item["expected_chunk_id"])
        if chunk is None:
            raise ValueError(f"{question_id}: expected_chunk_id is not in the index")
        if (chunk["version"], chunk["setting"]) != (
            item["version"],
            item["expected_setting"],
        ):
            raise ValueError(f"{question_id}: version or setting does not match its chunk")


def hit_rate_at_k(
    golden_set: Sequence[Mapping[str, str]],
    retrieved_by_question_id: Mapping[str, Sequence[str]],
    k: int,
    expected_field: str = "expected_chunk_id",
) -> float:
    """Return the fraction of questions whose expected answer is in the top k.

    retrieved_by_question_id holds each question's results, best first. By
    default they are chunk IDs. To score by setting name, pass setting names
    and expected_field="expected_setting".
    """
    hits = 0
    for item in golden_set:
        top_results = retrieved_by_question_id[item["question_id"]][:k]
        if item[expected_field] in top_results:
            hits += 1
    return hits / len(golden_set)
