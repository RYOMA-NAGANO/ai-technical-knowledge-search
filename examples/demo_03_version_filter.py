"""Teaching example: compare semantic search with and without Kafka version filtering."""

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# These passages are classroom paraphrases, not quotations from official Kafka documentation.
DOCS = [
    {
        "version": "3.8",
        "setting": "linger.ms",
        "text": "In Kafka 3.8, the default value of linger.ms is 0 ms. It controls how long a producer waits to collect records into a batch before sending.",
        "source_url": "https://kafka.apache.org/38/generated/producer_config.html",
    },
    {
        "version": "4.0",
        "setting": "linger.ms",
        "text": "In Kafka 4.0, the default value of linger.ms is 5 ms. It controls how long a producer waits to collect records into a batch before sending.",
        "source_url": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "version": "3.8",
        "setting": "batch.size",
        "text": "In Kafka 3.8, batch.size controls the maximum batch size in bytes that the producer collects before sending.",
        "source_url": "https://kafka.apache.org/38/generated/producer_config.html",
    },
    {
        "version": "4.0",
        "setting": "batch.size",
        "text": "In Kafka 4.0, batch.size controls the maximum batch size in bytes that the producer collects before sending.",
        "source_url": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "version": "3.8",
        "setting": "retries",
        "text": "In Kafka 3.8, retries controls how many times the producer attempts a request again after a potentially temporary error.",
        "source_url": "https://kafka.apache.org/38/generated/producer_config.html",
    },
    {
        "version": "4.0",
        "setting": "retries",
        "text": "In Kafka 4.0, retries controls how many times the producer attempts a request again after a potentially temporary error.",
        "source_url": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
]


def print_ranked_results(
    title: str,
    documents: list[dict[str, str]],
    document_embeddings: np.ndarray,
    query_embedding: np.ndarray,
) -> None:
    print(f"\n{title}")
    print("-" * 72)

    if not documents:
        print("No matching documents.")
        return

    # The document vectors are normalized, so their dot products are cosine similarities.
    scores = document_embeddings @ query_embedding
    ranked_indices = np.argsort(scores)[::-1]

    for rank, index in enumerate(ranked_indices, start=1):
        doc = documents[index]
        print(
            f"{rank}. version={doc['version']} | setting={doc['setting']} "
            f"| cosine_similarity={scores[index]:.4f}"
        )
        print(f"   {doc['text']}")
        print(f"   Source: {doc['source_url']}")


def main() -> None:
    print("=" * 72)
    print("DEMO 3: SEMANTIC SEARCH WITH METADATA FILTERING")
    print("Teaching paraphrases only; these are not official quotations.")
    print("=" * 72)
    print(f"Loading model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    # Encode the teaching documents once; later select only the vectors to compare.
    document_texts = [doc["text"] for doc in DOCS]
    all_document_embeddings = model.encode(
        document_texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    print(f"Encoded {len(DOCS)} documents; embedding matrix shape: {all_document_embeddings.shape}")
    print("Similarity scores are model scores, not probabilities or correctness guarantees.")

    available_versions = sorted({doc["version"] for doc in DOCS})

    while True:
        version = input("\nKafka version (3.8 or 4.0; 'exit' to quit): ").strip()

        if version.lower() == "exit":
            print("Goodbye.")
            break
        if not version:
            print("Version cannot be empty. Please try again.")
            continue

        version_docs = [doc for doc in DOCS if doc["version"] == version]
        if not version_docs:
            print(f"No documents are available for Kafka {version}.")
            print("Available versions:", ", ".join(available_versions))
            continue

        query = input("English question (or 'exit' to quit): ").strip()
        if query.lower() == "exit":
            print("Goodbye.")
            break
        if not query:
            print("Question cannot be empty. Please try again.")
            continue

        query_embedding = model.encode(
            query,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        # Without filtering: compare and rank documents from every available version.
        print(f"\nQuery: {query}")
        print_ranked_results(
            "WITHOUT METADATA FILTERING (all versions)",
            DOCS,
            all_document_embeddings,
            query_embedding,
        )

        # Filter documents and vectors by the requested version before scoring.
        version_embeddings = np.array(
            [all_document_embeddings[index] for index, doc in enumerate(DOCS) if doc["version"] == version]
        )
        print_ranked_results(
            f"WITH METADATA FILTERING (Kafka {version} only)",
            version_docs,
            version_embeddings,
            query_embedding,
        )


if __name__ == "__main__":
    main()
