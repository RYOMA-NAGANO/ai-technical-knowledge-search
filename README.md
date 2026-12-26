# AI Technical Knowledge Search

## Project Overview

This repository is a student starter template for an AI-powered technical knowledge search engine. The planned application will search Kafka's official producer configuration documentation for a user question and a selected Kafka version, then return relevant passages with source links. A later project phase may use an LLM to draft an answer grounded in those passages.

**This repository is a starter template, not a completed RAG application.** Core ingestion, chunking, embedding, retrieval, and evaluation logic is intentionally left for the student.

## Learning Objectives

By working through the milestones, you will learn to:

- Build a small document ingestion and processing pipeline.
- Preserve source text, version, setting name, and source URL through chunking.
- Use `all-MiniLM-L6-v2` to represent text as vectors.
- Compare normalized vectors with cosine similarity.
- Filter documents by version before retrieval and return the top-K results.
- Evaluate retrieval against a verified set of questions using Hit@1 and Hit@5.
- Explain implementation choices, actual failures when they occur, and trade-offs in your own words. If no failure occurs, discuss test coverage and difficulty.

## Problem Statement

Kafka configuration behavior can vary between software versions. A search result that is relevant to the question can still be wrong if it comes from the wrong version. The planned command-line application will accept a natural-language question and a Kafka version, retrieve evidence from that version's documentation, and show the matching passage and its official source link.

In the first phase, the application stops at retrieval. It does not generate an answer with an LLM.

## High-Level Architecture

```text
Kafka official documentation
          |
          v
  Ingestion and parsing
          |
          v
  Chunks with version, setting, text, and source URL
          |
          v
  Embeddings for document chunks (computed during indexing)

User question + Kafka version
          |
          v
  Version metadata filter
          |
          v
  Query embedding -> cosine similarity -> top-K passages
          |
          v
  Terminal results with source links
```

The student will implement and verify each step. The diagram describes the intended flow, not code that is already complete.

## Technology Stack

- Python 3.12
- Sentence Transformers with `all-MiniLM-L6-v2`
- NumPy for vector operations
- Pytest for student-written tests

The first phase does not require an API key. OpenAI API access, FAISS, FastAPI, a UI, and cloud deployment are outside the current scope.

## Development Milestones

1. **Inspect the source and data shape.** Read the Kafka configuration pages and decide how to represent a configuration section.
2. **Collect a small corpus.** Save 10–20 configuration sections total from Kafka 3.8 and 4.0. Keep the version and official source URL with each section.
3. **Implement ingestion and chunking.** Extract sections and split them only where needed. Preserve complete configuration explanations and their metadata.
4. **Implement embeddings.** Use `all-MiniLM-L6-v2` for document chunks and questions. Normalize vectors if using their dot product as cosine similarity.
5. **Implement retrieval.** Filter by requested version first, score the remaining passages, sort them, and return top-K results.
6. **Build the terminal interaction.** Accept a question and version, and show matching text and source URLs.
7. **Create and verify a golden set.** Prepare at least 10 questions, confirm each expected setting and chunk ID against the official documentation, then calculate Hit@1 and Hit@5.
8. **Record what you learned.** Save real outputs and design decisions in `docs/learning_notes.md`. Analyze an actual retrieval failure if one occurred; otherwise discuss the coverage and difficulty of your test set.

Do not try to implement every milestone at once. Work on one module, run it, and inspect its output before moving on.

## Environment Setup

Create a virtual environment and install the listed dependencies on macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The embedding model is downloaded the first time your code loads it and then reused from the local cache. The model download requires network access. No API key is needed for the first phase.

The modules in `src/` contain starter function signatures and `TODO` markers. They intentionally raise `NotImplementedError` until you implement them. The complete teaching demos in `examples/` can run independently. Running `python -m src.main` before completing the relevant milestone is expected to stop with that error.

## Getting Started / Learning Path

Follow this order. Do not begin by asking an AI agent to implement the whole repository.

1. **Install dependencies.** Complete the Environment Setup above and activate `.venv`.
2. **Run the teaching demos in order.** They are working examples separate from the unfinished `src/` modules:

   ```bash
   python examples/demo_01_embedding.py
   python examples/demo_02_semantic_search.py
   python examples/demo_03_version_filter.py
   ```

   Demo 2 accepts repeated English questions; type `exit` to quit. Demo 3 asks for a Kafka version and a question, then compares search across all versions against search filtered to the requested version.
3. **Read the demo code.** Follow each input and output. Notice how text becomes vectors, how normalized vector dot products produce cosine-similarity scores, and how version filtering changes the candidate documents. The example passages are teaching paraphrases, not official quotations.
4. **Read [`docs/architecture.md`](docs/architecture.md).** Compare its intended pipeline with the three demos and identify what the demos do not implement.
5. **Follow [`docs/milestones.md`](docs/milestones.md).** Start with a small, verified corpus, then implement and inspect one module at a time.
6. **Use [`AGENTS.md`](AGENTS.md) with an AI coding agent.** Ask it to explain one module, its inputs and outputs, and a short implementation plan before making a focused change. Keep ownership of the design and verify the output yourself.
7. **Record your understanding** in [`docs/learning_notes.md`](docs/learning_notes.md), using actual outputs and measurements.

## Rebuilding the Knowledge Base and Reproducing Evaluation

The starter does not yet have a working knowledge-base builder or evaluation command. As part of your implementation, make `src.main` support this repeatable workflow:

```bash
python -m src.main --rebuild-index
python -m src.main --evaluate
```

Implement `--rebuild-index` to read the verified source files in `data/raw/`, regenerate chunks and their embeddings, and save the derived artifacts under `data/processed/`. Keep the small source corpus available in the repository (or document a repeatable way to collect it) so another run can rebuild from the same inputs. Implement `--evaluate` to load that index, read `data/golden_set.json`, retrieve results for each item, and print actual Hit@1 and Hit@5. Rebuilding from the same raw files with the same pinned dependencies should regenerate the knowledge base; evaluation should use the rebuilt index and the same golden set.

These commands describe the interface you are expected to build; they are **not implemented yet**. Record any additional model or preprocessing choices that affect reproducibility. Never fill the result section with predicted or invented metrics.

Each golden-set item has a unique `question_id`, including when two versions use identical question wording. Evaluation must match retrieval output to the golden set by `question_id`, then determine whether the verified `expected_chunk_id` appears in the top-K results. The two included examples have placeholder chunk IDs that you must replace after collecting and verifying your own chunks.

## Kafka Official Documentation Sources

- [Kafka 3.8 Producer Configuration](https://kafka.apache.org/38/generated/producer_config.html)
- [Kafka 4.0 Producer Configuration](https://kafka.apache.org/40/configuration/producer-configs/)

Use these official pages to verify source text and version-specific values. Do not copy a remembered value or treat a teaching paraphrase as an official quotation.

## Expected Behavior

After the student completes the first phase, a terminal session should:

1. Ask for a Kafka version and a natural-language question.
2. Search only chunks whose version matches the selected version.
3. Print the highest-ranked passages with their setting names and source URLs.
4. Avoid substituting another version when the selected version has no matching documents.

The expected behavior is a target for student implementation; it is not available in this starter template yet.

## Current Project Status

**Starter stage.** The repository structure, learning instructions, data shape, and module interfaces are prepared. The following remain for the student: document collection, ingestion, chunking, embedding, metadata filtering, semantic search, top-K retrieval, terminal interaction, golden-set verification, Hit@1/Hit@5 evaluation, and learning notes based on actual runs.

No retrieval metrics or project results have been generated. Do not claim performance or resume outcomes until you have measured and verified them yourself.
