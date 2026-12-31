"""Tests for src/retrieval.py.

Skipped where sentence-transformers is not installed, which includes CI.
"""

import pytest

pytest.importorskip("sentence_transformers")

import numpy as np

from src.retrieval import retrieve


class FakeModel:
    """Give every question the vector [1, 0], so scores are easy to predict."""

    def encode(self, texts, **options):
        return np.array([[1.0, 0.0] for _ in texts])


CHUNKS = [
    {"chunk_id": "3.8:acks:1", "version": "3.8"},
    {"chunk_id": "4.0:acks:1", "version": "4.0"},
    {"chunk_id": "4.0:retries:1", "version": "4.0"},
]
# The 3.8 chunk is the best match, so a missing version filter is noticed.
EMBEDDINGS = np.array([[1.0, 0.0], [0.6, 0.8], [0.8, 0.6]])


def test_only_the_requested_version_is_ranked_best_first():
    results = retrieve("question", "4.0", CHUNKS, EMBEDDINGS, FakeModel())

    assert [r["chunk_id"] for r in results] == ["4.0:retries:1", "4.0:acks:1"]
    assert [r["score"] for r in results] == pytest.approx([0.8, 0.6])


def test_top_k_limits_the_number_of_results():
    results = retrieve("question", "4.0", CHUNKS, EMBEDDINGS, FakeModel(), top_k=1)

    assert [r["chunk_id"] for r in results] == ["4.0:retries:1"]


def test_unavailable_version_returns_nothing():
    assert retrieve("question", "9.9", CHUNKS, EMBEDDINGS, FakeModel()) == []
