"""Tests for the question-answering parts of src/main.py, without a real LLM."""

import json

import numpy as np
import pytest

from src.main import format_debug, format_result, get_answer, save_trace


class FakeModel:
    """Give every question the same vector, so scores are easy to predict."""

    def __init__(self, vector):
        self.vector = vector

    def encode(self, texts, **options):
        return np.array([self.vector for _ in texts])


CHUNKS = [
    {
        "chunk_id": f"{version}:linger.ms:1",
        "version": version,
        "setting": "linger.ms",
        "text": f"linger.ms\nDefault: {default}",
        "source_url": f"https://example.com/{version}",
    }
    for version, default in [("3.8", "0"), ("4.0", "5")]
]
EMBEDDINGS = np.array([[1.0, 0.0], [1.0, 0.0]])
SAME_TOPIC = FakeModel([1.0, 0.0])  # Score 1.0
OTHER_TOPIC = FakeModel([0.0, 1.0])  # Score 0.0


def must_not_be_called(messages):
    raise AssertionError("The LLM was called")


def test_llm_sees_only_the_requested_version():
    def fake_llm(messages):
        assert "Default: 5" in messages[-1]["content"]
        assert "Default: 0" not in messages[-1]["content"]
        return "The default is 5 [S1]."

    result = get_answer(
        "question", "4.0", CHUNKS, EMBEDDINGS, SAME_TOPIC, fake_llm
    )

    assert result["status"] == "answered"
    assert result["evidence"]["S1"]["chunk_id"] == "4.0:linger.ms:1"


@pytest.mark.parametrize(
    ("version", "model"), [("9.9", SAME_TOPIC), ("4.0", OTHER_TOPIC)]
)
def test_unsupported_version_or_unrelated_question_never_reaches_the_llm(version, model):
    result = get_answer(
        "question", version, CHUNKS, EMBEDDINGS, model, must_not_be_called
    )

    assert result["status"] == "refused"
    assert result["evidence"] == {}
    assert result["messages"] is None


EVIDENCE = {
    "S1": {"chunk_id": "4.0:linger.ms:1", "source_url": "https://example.com/one"},
    "S2": {"chunk_id": "4.0:acks:1", "source_url": "https://example.com/two"},
}


def test_answer_lists_each_cited_source_once():
    result = {"status": "answered", "answer": "It is 5 [S1]. Yes [S1].", "problems": []}

    text = format_result({**result, "evidence": EVIDENCE})

    assert text.startswith("It is 5 [S1]. Yes [S1].")
    assert text.count("https://example.com/one") == 1
    assert "https://example.com/two" not in text


def test_invalid_reply_is_not_shown_as_an_answer():
    result = {"status": "invalid", "answer": "It is 7.", "problems": ["no citation"]}

    text = format_result(result)

    assert "It is 7." not in text
    assert "no citation" in text


def test_refusal_and_error_have_different_messages():
    refused = {"status": "refused", "answer": None, "problems": []}
    error = {"status": "error", "answer": None, "problems": ["Ollama is not running"]}

    assert "Not enough evidence" in format_result(refused)
    assert "Ollama is not running" in format_result(error)


def test_debug_shows_ranking_input_raw_output_and_citations():
    reply = "INSUFFICIENT_EVIDENCE, but maybe 5 [S1]."
    result = get_answer(
        "my question", "4.0", CHUNKS, EMBEDDINGS, SAME_TOPIC, lambda messages: reply
    )

    text = format_debug(result)

    assert result["status"] == "invalid"
    assert "1. 4.0:linger.ms:1 (1.0000) S1" in text
    assert "Question: my question" in text
    assert reply in text  # Hidden from normal users, but needed here.
    assert "cited S1" in text


def test_debug_shows_the_ranking_when_the_minimum_score_stops_the_question():
    result = get_answer(
        "question", "4.0", CHUNKS, EMBEDDINGS, OTHER_TOPIC, must_not_be_called
    )

    text = format_debug(result)

    assert "1. 4.0:linger.ms:1 (0.0000) not sent to the LLM" in text
    assert "the LLM was not asked" in text


def test_each_trace_is_added_as_one_json_line(tmp_path):
    path = tmp_path / "traces.jsonl"
    result = get_answer(
        "question", "4.0", CHUNKS, EMBEDDINGS, SAME_TOPIC, lambda messages: "5 [S1]."
    )

    save_trace(result, path)
    save_trace(result, path)

    records = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    assert len(records) == 2
    assert records[0]["answer"] == "5 [S1]."
    assert records[0]["retrieved"] == result["retrieved"]
    assert records[0]["llm"]["model"]
