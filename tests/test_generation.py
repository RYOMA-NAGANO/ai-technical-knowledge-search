"""Tests for src/generation.py. They use fake replies, so Ollama is not needed."""

import io
import json
import urllib.request

import pytest

from src.generation import GenerationError, answer_question, build_messages, generate


EVIDENCE = {
    "S1": {"version": "4.0", "text": "linger.ms\nDefault: 5"},
    "S2": {"version": "4.0", "text": "batch.size\nDefault: 16384"},
}


def test_messages_contain_the_passages_version_and_question():
    system, user = build_messages("What is the default?", "4.0", EVIDENCE)

    assert "INSUFFICIENT_EVIDENCE" in system["content"]
    assert "[S1] (Kafka 4.0)\nlinger.ms\nDefault: 5" in user["content"]
    assert "[S2] (Kafka 4.0)\nbatch.size" in user["content"]
    assert user["content"].endswith("Kafka version: 4.0\nQuestion: What is the default?")


@pytest.mark.parametrize(
    ("reply", "status"),
    [
        ("The default is 5 [S1].", "answered"),
        ("INSUFFICIENT_EVIDENCE", "refused"),
        ("The default is 5.", "invalid"),
        ("The default is 5 [S99].", "invalid"),
        ("It is not mentioned, so the answer is INSUFFICIENT_EVIDENCE.", "invalid"),
    ],
)
def test_reply_decides_the_status(reply, status):
    result = answer_question("question", "4.0", EVIDENCE, ask_llm=lambda messages: reply)

    assert result["status"] == status
    assert result["answer"] == reply
    assert bool(result["problems"]) == (status == "invalid")


def test_no_evidence_is_refused_without_asking_the_llm():
    def must_not_be_called(messages):
        raise AssertionError("The LLM was called")

    result = answer_question("question", "9.9", {}, ask_llm=must_not_be_called)

    assert result["status"] == "refused"


def test_llm_failure_is_an_error_not_a_refusal():
    def fail(messages):
        raise GenerationError("Ollama is not running")

    result = answer_question("question", "4.0", EVIDENCE, ask_llm=fail)

    assert result["status"] == "error"
    assert result["problems"] == ["Ollama is not running"]
    assert result["llm_seconds"] is not None  # Needed to recognize a timeout.


def fake_ollama(monkeypatch, body: bytes) -> None:
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda request, timeout: io.BytesIO(body)
    )


def test_generate_returns_the_reply_text(monkeypatch):
    fake_ollama(monkeypatch, json.dumps({"message": {"content": " 5 [S1]\n"}}).encode())

    assert generate([]) == "5 [S1]"


@pytest.mark.parametrize(
    "body",
    [
        b"not json",
        b"{}",
        b'{"message": {"content": ""}}',
        b'{"message": {"content": "The def"}, "done_reason": "length"}',
    ],
)
def test_unusable_replies_raise_generation_error(monkeypatch, body):
    fake_ollama(monkeypatch, body)

    with pytest.raises(GenerationError):
        generate([])


@pytest.mark.parametrize("error", [ConnectionRefusedError(), TimeoutError()])
def test_connection_problems_raise_generation_error(monkeypatch, error):
    def fail(request, timeout):
        raise error

    monkeypatch.setattr(urllib.request, "urlopen", fail)

    with pytest.raises(GenerationError, match="Could not get a reply"):
        generate([])
