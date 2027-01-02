"""Tests for src/evidence.py."""

import pytest

from src.evidence import build_evidence, check_citations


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


EVIDENCE = {"S1": {"version": "4.0"}, "S2": {"version": "4.0"}, "S3": {"version": "3.8"}}


@pytest.mark.parametrize(
    "answer",
    [
        "The default is 5 [S1].",
        "The default is 5 [S1][S2].",
        "INSUFFICIENT_EVIDENCE",
        " INSUFFICIENT_EVIDENCE\n",
    ],
)
def test_valid_answers_and_refusals_have_no_problems(answer):
    assert check_citations(answer, EVIDENCE, "4.0") == []


@pytest.mark.parametrize(
    ("answer", "problem"),
    [
        ("The default is 5.", "no citation"),
        ("The default is 5 [S99].", "S99 was not supplied"),
        ("The default is 5 [S1][S99].", "S99 was not supplied"),
        ("The default is 0 [S3].", "S3 is not from Kafka 4.0"),
        ("INSUFFICIENT_EVIDENCE. The default is 5 [S1].", "mixes a refusal"),
    ],
)
def test_invalid_answers_are_reported(answer, problem):
    problems = check_citations(answer, EVIDENCE, "4.0")

    assert len(problems) == 1
    assert problem in problems[0]


def test_wrong_claim_with_a_real_citation_is_not_detected():
    # Known limit: the code checks the ID and version, not the meaning.
    evidence = {"S1": {"version": "4.0", "text": "linger.ms\nDefault: 5"}}

    assert check_citations("The default is 0 [S1].", evidence, "4.0") == []
