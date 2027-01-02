"""Number retrieved passages so an answer can cite them."""

import re
from typing import Any, Mapping, Sequence


# The LLM must reply with exactly this when the passages are not enough.
INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
CITATION_PATTERN = re.compile(r"\[(S\d+)\]")


def build_evidence(results: Sequence[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """Return the passages keyed by evidence ID: S1 is the best result.

    The IDs are only valid for one question. The next question starts at S1 again.
    """
    evidence = {}
    for number, result in enumerate(results, start=1):
        evidence[f"S{number}"] = {
            "chunk_id": result["chunk_id"],
            "version": result["version"],
            "text": result["text"],
            "source_url": result["source_url"],
        }
    return evidence


def check_citations(
    answer: str, evidence: Mapping[str, Mapping[str, Any]], version: str
) -> list[str]:
    """Return the citation problems found. An empty list means none were found.

    This cannot tell whether a passage really supports the claim.
    """
    if answer.strip() == INSUFFICIENT_EVIDENCE:
        return []
    if INSUFFICIENT_EVIDENCE in answer:
        return ["The answer mixes a refusal with other text"]

    cited_ids = CITATION_PATTERN.findall(answer)
    if not cited_ids:
        return ["The answer has no citation"]

    problems = []
    for evidence_id in cited_ids:
        # Check that the ID exists first; looking up a missing ID would crash.
        if evidence_id not in evidence:
            problems.append(f"{evidence_id} was not supplied as evidence")
        elif evidence[evidence_id]["version"] != version:
            problems.append(f"{evidence_id} is not from Kafka {version}")
    return problems
