"""Teaching example: encode several text passages into same-length vectors."""

from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# These are classroom examples, not quotations from official Kafka documentation.
DOCS = [
    "Kafka groups messages into batches before sending.",
    "Kafka collects multiple records and sends them together.",
    "Kafka retries failed requests.",
    "Docker runs applications inside containers.",
]


def main() -> None:
    print("=" * 72)
    print("DEMO 1: TEXT TO EMBEDDINGS")
    print("Teaching examples only; these are not official document quotations.")
    print("=" * 72)
    print(f"Loading model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    print("\nEncoding teaching examples (not official quotations)...")
    embeddings = model.encode(DOCS, normalize_embeddings=True, show_progress_bar=False)

    for index, text in enumerate(DOCS):
        vector = embeddings[index]
        print("\n" + "-" * 72)
        print(f"Original text {index + 1}: {text}")
        print("First 10 vector values:", vector[:10])
        print(f"Vector dimension: {vector.shape[0]}")

    print("\n" + "=" * 72)
    print(f"Embedding Matrix actual shape: {embeddings.shape}")
    print("=" * 72)


if __name__ == "__main__":
    main()
