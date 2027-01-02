"""Ask a local LLM to answer a question from numbered evidence."""

import json
import time
import urllib.request
from typing import Any, Callable, Mapping

from src.evidence import INSUFFICIENT_EVIDENCE, check_citations


OLLAMA_URL = "http://localhost:11434/api/chat"
LLM_NAME = "qwen3:8b"
TIMEOUT_SECONDS = 120

# Keep these settings the same when comparing experiments.
LLM_OPTIONS = {"temperature": 0, "num_ctx": 8192}

INSTRUCTIONS = f"""Answer the question using only the numbered passages.
Cite the passage that supports each claim, like [S1]. To cite two passages, write [S1][S2].
If the passages do not contain the answer, reply with exactly {INSUFFICIENT_EVIDENCE} and nothing else."""


class GenerationError(Exception):
    """The LLM could not be reached or did not return a usable reply."""


def build_messages(
    question: str, version: str, evidence: Mapping[str, Mapping[str, Any]]
) -> list[dict[str, str]]:
    """Return the instructions, the numbered passages, and the question."""
    passages = "\n\n".join(
        f"[{evidence_id}] (Kafka {item['version']})\n{item['text']}"
        for evidence_id, item in evidence.items()
    )
    user_text = f"{passages}\n\nKafka version: {version}\nQuestion: {question}"
    return [
        {"role": "system", "content": INSTRUCTIONS},
        {"role": "user", "content": user_text},
    ]


def generate(messages: list[dict[str, str]]) -> str:
    """Send the messages to Ollama and return the reply text."""
    body = {
        "model": LLM_NAME,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": LLM_OPTIONS,
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            reply = json.load(response)
    except OSError as error:  # Not running, model not installed, or timeout.
        raise GenerationError(
            f"Could not get a reply from Ollama ({error}). "
            f"Check that it is running and that '{LLM_NAME}' is installed."
        ) from error
    except ValueError as error:
        raise GenerationError("Ollama returned a reply that is not JSON") from error

    try:
        text = reply["message"]["content"].strip()
    except (KeyError, TypeError, AttributeError) as error:
        raise GenerationError("Ollama returned a reply without text") from error
    if not text:
        raise GenerationError("Ollama returned an empty reply")
    if reply.get("done_reason") == "length":
        raise GenerationError("The reply was cut off before it was finished")
    return text


def answer_question(
    question: str,
    version: str,
    evidence: Mapping[str, Mapping[str, Any]],
    ask_llm: Callable[[list[dict[str, str]]], str] = generate,
) -> dict[str, Any]:
    """Return the status, the LLM's raw answer, any problems, and debug details.

    The status is one of:
    "answered": passed the citation checks, which do not prove it is correct
    "refused":  the evidence is missing or not enough
    "invalid":  the answer broke the citation rules, so do not show it as an answer
    "error":    the LLM failed, which says nothing about the evidence

    "messages" and "llm_seconds" are None when the LLM was not asked.
    """
    result = {
        "status": "refused",
        "answer": None,
        "problems": [],
        "messages": None,
        "llm_seconds": None,
    }
    # For example, an unsupported version. Without evidence, never ask the LLM.
    if not evidence:
        return result

    result["messages"] = build_messages(question, version, evidence)
    start = time.perf_counter()
    try:
        answer = ask_llm(result["messages"])
    except GenerationError as error:
        result["llm_seconds"] = time.perf_counter() - start
        return {**result, "status": "error", "problems": [str(error)]}
    result["llm_seconds"] = time.perf_counter() - start

    problems = check_citations(answer, evidence, version)
    if problems:
        status = "invalid"
    elif answer.strip() == INSUFFICIENT_EVIDENCE:
        status = "refused"
    else:
        status = "answered"
    return {**result, "status": status, "answer": answer, "problems": problems}
