"""Number retrieved passages so an answer can cite them."""

from typing import Any, Mapping, Sequence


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
