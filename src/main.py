"""Command-line entry point for the student-built search application."""

import argparse
from pathlib import Path

from src.chunking import chunk_sections
from src.embedding import embed_texts, load_index, load_model, save_index
from src.ingestion import load_sections
from src.retrieval import retrieve


RAW_FOLDER = Path("data/raw")
INDEX_FOLDER = Path("data/processed")


def rebuild_index() -> None:
    """Read the source files, then create and save chunks and their vectors."""
    sections = load_sections(sorted(RAW_FOLDER.glob("*.json")))
    chunks = chunk_sections(sections)

    model = load_model()
    embeddings = embed_texts([chunk["text"] for chunk in chunks], model)

    save_index(chunks, embeddings, INDEX_FOLDER)
    print(f"Sections: {len(sections)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Embedding matrix shape: {embeddings.shape}")
    print(f"Saved to: {INDEX_FOLDER}")


def search() -> None:
    """Ask for a version and question until the user types 'exit'."""
    if not (INDEX_FOLDER / "embeddings.npy").exists():
        print("No index found. Run: python -m src.main --rebuild-index")
        return

    chunks, embeddings = load_index(INDEX_FOLDER)
    model = load_model()
    available_versions = sorted({chunk["version"] for chunk in chunks})

    while True:
        version = input("\nKafka version (or 'exit'): ").strip()
        if version.lower() == "exit":
            return
        query = input("English question (or 'exit'): ").strip()
        if query.lower() == "exit":
            return
        if not query:
            print("Question cannot be empty.")
            continue

        results = retrieve(query, version, chunks, embeddings, model)
        if not results:
            print(f"Not found: no documents for Kafka version '{version}'.")
            print("Available versions:", ", ".join(available_versions))
            continue

        for rank, result in enumerate(results, start=1):
            print(f"\n{rank}. {result['chunk_id']} (score={result['score']:.4f})")
            print(result["text"])
            print(f"Source: {result['source_url']}")


def main() -> None:
    """Run the command selected on the command line."""
    parser = argparse.ArgumentParser(description="Search Kafka producer settings.")
    parser.add_argument(
        "--rebuild-index",
        action="store_true",
        help="regenerate chunks and embeddings from data/raw",
    )
    args = parser.parse_args()

    if args.rebuild_index:
        rebuild_index()
        return

    # TODO: Add --evaluate to calculate Hit@1 and Hit@5.
    search()


if __name__ == "__main__":
    main()
