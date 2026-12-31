"""Turn retrieved chunks back into complete configuration sections."""

from typing import Any, Mapping, Sequence


def expand_to_sections(
    results: Sequence[Mapping[str, Any]], sections: Sequence[Mapping[str, str]]
) -> list[dict[str, Any]]:
    """Return the full official section for each setting found, best first.

    Search uses small chunks, but one chunk can be misleading on its own. The
    text comes from the source record, so it is the original wording and order.
    When several chunks belong to one section, it appears once, with the best
    score and the IDs of all chunks that were found.
    """
    sections_by_key = {(s["version"], s["setting"]): s for s in sections}

    expanded = {}
    for result in results:
        # The version is part of the key, so versions are never mixed.
        key = (result["version"], result["setting"])
        if key not in expanded:
            # Results are sorted, so the first chunk has the best score.
            expanded[key] = {
                **sections_by_key[key],
                "score": result["score"],
                "chunk_ids": [],
            }
        expanded[key]["chunk_ids"].append(result["chunk_id"])
    return list(expanded.values())
