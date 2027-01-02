"""Tests for src/evidence.py."""

from src.evidence import build_evidence


def make_result(number: int) -> dict:
    return {
        "chunk_id": f"4.0:linger.ms:{number}",
        "version": "4.0",
        "setting": "linger.ms",
        "text": f"Part {number}",
        "source_url": "https://example.com/linger.ms",
        "score": 0.5,
    }


def test_results_are_numbered_in_rank_order():
    # Part 2 ranked first, so it must become S1.
    evidence = build_evidence([make_result(2), make_result(1)])

    assert list(evidence) == ["S1", "S2"]
    assert evidence["S1"] == {
        "chunk_id": "4.0:linger.ms:2",
        "version": "4.0",
        "text": "Part 2",
        "source_url": "https://example.com/linger.ms",
    }


def test_no_results_give_no_evidence():
    assert build_evidence([]) == {}
