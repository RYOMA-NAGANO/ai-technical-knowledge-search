"""Tests for src/evaluation.py."""

import pytest

from src.evaluation import check_golden_set, hit_rate_at_k


GOLDEN = [
    {
        "question_id": "q1",
        "version": "4.0",
        "expected_setting": "acks",
        "expected_chunk_id": "4.0:acks:1",
    },
    {
        "question_id": "q2",
        "version": "4.0",
        "expected_setting": "retries",
        "expected_chunk_id": "4.0:retries:1",
    },
]
CHUNKS = [
    {"chunk_id": "4.0:acks:1", "version": "4.0", "setting": "acks"},
    {"chunk_id": "4.0:retries:1", "version": "4.0", "setting": "retries"},
]


def test_hit_rate_counts_only_the_top_k():
    # q1 is right at rank 1. q2 is right at rank 2.
    retrieved = {
        "q1": ["4.0:acks:1", "4.0:retries:1"],
        "q2": ["4.0:acks:1", "4.0:retries:1"],
    }

    assert hit_rate_at_k(GOLDEN, retrieved, k=1) == 0.5
    assert hit_rate_at_k(GOLDEN, retrieved, k=2) == 1.0


def test_hit_rate_can_score_by_setting_name():
    retrieved = {"q1": ["acks"], "q2": ["acks"]}

    assert hit_rate_at_k(GOLDEN, retrieved, 1, "expected_setting") == 0.5


def test_valid_golden_set_is_accepted():
    check_golden_set(GOLDEN, CHUNKS)


def test_repeated_question_id_is_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        check_golden_set([GOLDEN[0], GOLDEN[0]], CHUNKS)


def test_label_that_is_not_in_the_index_is_rejected():
    with pytest.raises(ValueError, match="not in the index"):
        check_golden_set(GOLDEN, CHUNKS[:1])


def test_label_from_another_version_is_rejected():
    wrong = {**GOLDEN[0], "version": "3.8"}
    with pytest.raises(ValueError, match="does not match"):
        check_golden_set([wrong], CHUNKS)
