"""Command-line entry point for the student-built search application."""

import argparse
from pathlib import Path

from src.chunking import chunk_sections
from src.embedding import embed_texts, load_model, save_index
from src.ingestion import load_sections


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

    # TODO: Ask for a version and question, then display retrieved passages.
    # TODO: Add --evaluate to calculate Hit@1 and Hit@5.
    raise NotImplementedError


if __name__ == "__main__":
    main()
