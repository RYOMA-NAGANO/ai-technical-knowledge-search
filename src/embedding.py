"""Create normalized embeddings for document passages and user questions."""

import json
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_model() -> SentenceTransformer:
    """Load the configured Sentence Transformers model once for a run."""
    return SentenceTransformer(MODEL_NAME)


def embed_texts(texts: Sequence[str], model: SentenceTransformer) -> np.ndarray:
    """Return one normalized embedding vector for each input text."""
    return model.encode(
        list(texts), normalize_embeddings=True, show_progress_bar=False
    )


def save_index(
    chunks: Sequence[Mapping[str, str]], embeddings: np.ndarray, folder: Path
) -> None:
    """Save chunks and vectors. Row i of the matrix belongs to chunks[i]."""
    folder.mkdir(parents=True, exist_ok=True)
    chunks_json = json.dumps(list(chunks), ensure_ascii=False, indent=2)
    (folder / "chunks.json").write_text(chunks_json, encoding="utf-8")
    np.save(folder / "embeddings.npy", embeddings)


def load_index(folder: Path) -> tuple[list[dict[str, str]], np.ndarray]:
    """Load the saved chunks and vectors, and check that their counts match."""
    chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
    embeddings = np.load(folder / "embeddings.npy")
    if len(chunks) != len(embeddings):
        raise ValueError(
            f"{len(chunks)} chunks but {len(embeddings)} vectors; rebuild the index"
        )
    return chunks, embeddings
