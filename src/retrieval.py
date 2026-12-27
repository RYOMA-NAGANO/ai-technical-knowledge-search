"""Filter passages by Kafka version and rank them for a natural-language query."""

from typing import Mapping, Sequence

import numpy as np
from sentence_transformers import SentenceTransformer

from src.embedding import embed_texts


def retrieve(
    query: str,
    version: str,
    chunks: Sequence[Mapping[str, str]],
    chunk_embeddings: np.ndarray,
    model: SentenceTransformer,
    top_k: int = 5,
) -> list[dict[str, str | float]]:
    """Return the highest-scoring chunks from the requested version only.

    Each result is a chunk plus its cosine-similarity "score". The list is
    empty when the version has no chunks; other versions are never used.
    """
    # Step 1: find the rows that belong to the requested version.
    rows = [i for i, chunk in enumerate(chunks) if chunk["version"] == version]
    if not rows:
        return []

    # Step 2: use the same rows for both, so chunks and vectors stay aligned.
    version_chunks = [chunks[i] for i in rows]
    version_embeddings = chunk_embeddings[rows]

    # Step 3: vectors are normalized, so the dot product is cosine similarity.
    query_embedding = embed_texts([query], model)[0]
    scores = version_embeddings @ query_embedding

    # Step 4: sort from highest to lowest score and keep the first top_k.
    best_rows = np.argsort(scores)[::-1][:top_k]
    return [{**version_chunks[i], "score": float(scores[i])} for i in best_rows]
