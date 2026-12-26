"""Create normalized embeddings for document passages and user questions."""

from typing import Sequence

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_model() -> SentenceTransformer:
    """Load the configured Sentence Transformers model once for a run."""
    # TODO: Load MODEL_NAME and return the model.
    raise NotImplementedError


def embed_texts(texts: Sequence[str], model: SentenceTransformer) -> np.ndarray:
    """Return one normalized embedding vector for each input text."""
    # TODO: Encode the texts with the model and normalize the resulting vectors.
    raise NotImplementedError
