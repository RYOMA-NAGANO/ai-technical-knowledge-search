"""Filter passages by Kafka version and rank them for a natural-language query."""

from typing import Mapping, Sequence

import numpy as np
from sentence_transformers import SentenceTransformer


def retrieve(
    query: str,
    version: str,
    chunks: Sequence[Mapping[str, str]],
    chunk_embeddings: np.ndarray,
    model: SentenceTransformer,
    top_k: int = 5,
) -> list[dict[str, str | float]]:
    """Return the highest-scoring chunks from the requested version only.

    Each returned item should include the chunk ID, version, setting, text,
    source URL, and actual cosine-similarity score. Do not silently fall back
    to another version when no matching chunks exist.
    """
    # TODO: Filter chunks and their vectors by version before scoring and sorting.
    raise NotImplementedError
