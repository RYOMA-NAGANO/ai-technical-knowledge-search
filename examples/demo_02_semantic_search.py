"""Teaching example: use dot products of normalized vectors for semantic search."""

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# These simplified sentences are teaching examples, not official Kafka quotations.
# The official links are for checking the settings and do not identify these as source text.
DOCS = [
    {
        "setting": "linger.ms",
        "version": "Kafka producer configuration (teaching paraphrase)",
        "text": "A producer can wait briefly to collect records into a batch before sending it.",
        "source": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "setting": "batch.size",
        "version": "Kafka producer configuration (teaching paraphrase)",
        "text": "This setting controls the maximum size of a batch of records the producer collects before sending.",
        "source": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "setting": "retries",
        "version": "Kafka producer configuration (teaching paraphrase)",
        "text": "This setting controls how many times the producer retries a request after a potentially transient error.",
        "source": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "setting": "compression.type",
        "version": "Kafka producer configuration (teaching paraphrase)",
        "text": "This setting chooses the compression type applied to data batches sent by the producer.",
        "source": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
    {
        "setting": "request.timeout.ms",
        "version": "Kafka producer configuration (teaching paraphrase)",
        "text": "This setting controls how long the producer waits for a broker response before timing out a request.",
        "source": "https://kafka.apache.org/40/configuration/producer-configs/",
    },
]

TOP_K = 3


def search(query: str, model: SentenceTransformer, document_embeddings: np.ndarray) -> None:
    print("\n" + "=" * 72)
    print(f"Query: {query}")

    # Step 1: Encode the query with the same model and normalization as the documents.
    print("\nSTEP 1: ENCODE THE QUERY")
    query_embedding = model.encode(query, normalize_embeddings=True, show_progress_bar=False)
    print("First 5 query embedding values:", query_embedding[:5])
    print("Query embedding dimension:", query_embedding.shape[0])

    # Step 2: The dot product of normalized vectors is cosine similarity.
    print("\nSTEP 2: CALCULATE COSINE SIMILARITY")
    scores = document_embeddings @ query_embedding
    for index, doc in enumerate(DOCS):
        print(f"  {doc['setting']}: cosine similarity = {scores[index]:.4f}")

    # Step 3: Rank all candidate documents from highest to lowest score.
    print("\nSTEP 3: RANK DOCUMENTS (HIGH TO LOW)")
    ranked_indices = np.argsort(scores)[::-1]
    for rank, index in enumerate(ranked_indices, start=1):
        print(f"  {rank}. {DOCS[index]['setting']} (score={scores[index]:.4f})")

    # Step 4: Return only the first K documents in the ranking.
    print(f"\nSTEP 4: RETURN TOP-{TOP_K} RESULTS")
    for rank, index in enumerate(ranked_indices[:TOP_K], start=1):
        doc = DOCS[index]
        print(f"  {rank}. {doc['setting']} (cosine similarity={scores[index]:.4f})")
        print(f"     {doc['text']}")
        print(f"     Source for checking: {doc['source']}")
    print("=" * 72)


def main() -> None:
    print("=" * 72)
    print("DEMO 2: INTERACTIVE SEMANTIC SEARCH")
    print("Teaching examples only; these are paraphrases, not official quotations.")
    print("=" * 72)
    print(f"Loading model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    document_texts = [doc["text"] for doc in DOCS]
    document_embeddings = model.encode(
        document_texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    print(f"Encoded {len(DOCS)} documents; embedding matrix shape: {document_embeddings.shape}")

    print("\nNote: similarity is a model score, not a probability or a guarantee of correctness.")

    while True:
        query = input("\nEnter an English question (or 'exit' to quit): ").strip()

        if query.lower() == "exit":
            print("Goodbye.")
            break

        if not query:
            print("Question cannot be empty. Please try again.")
            continue

        search(query, model, document_embeddings)


if __name__ == "__main__":
    main()
