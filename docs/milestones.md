# Development Milestones

Complete one milestone at a time. Before moving on, run the code you have and record what you observed.

## Lesson Schedule

- **Before Lesson 2:** complete Milestones 1–5 (retrieval only) and send the materials below to the teacher for review.
- **Lesson 2:** review retrieval, then add LLM answers with citations.
- **Lesson 3:** review design trade-offs, resume wording, and interview practice (Milestone 6).

Materials to send before Lesson 2:

- [ ] Code
- [ ] Run instructions (README)
- [ ] Golden set with 10 questions
- [ ] Real Hit@1 and Hit@5 results, plus the unavailable-version test
- [ ] Problems encountered (`docs/learning_notes.md`)

## Milestone 1: Collect a Small, Verifiable Corpus

- [x] Collect 10–20 Kafka producer configuration sections total across versions 3.8 and 4.0.
- [x] Record version, setting name, source text, and official URL.
- [x] Student: verify version-specific claims against the linked official page.

Collected on 2026-12-27: 8 settings × 2 versions = 16 records in `data/raw/kafka-3.8.json` and `data/raw/kafka-4.0.json`. Settings: `linger.ms`, `batch.size`, `retries`, `acks`, `compression.type`, `request.timeout.ms`, `delivery.timeout.ms`, `buffer.memory`.

Sources (each record's `source_url` links directly to its section):

- [Kafka 3.8 Producer Configuration](https://kafka.apache.org/38/generated/producer_config.html)
- [Kafka 4.0 Producer Configuration](https://kafka.apache.org/40/configuration/producer-configs/)

The wording is official. Only HTML tags and layout whitespace were changed. Each `text` includes the setting name, description, and the Type / Default / Valid Values / Importance rows.

## Milestone 2: Ingestion and Chunking

- Implement ingestion for the JSON files in `data/raw/`.
- Start with one configuration section per chunk, keeping the setting name, explanation, and default value together.
- Decide how to handle sections longer than the embedding model's 256-token input limit. Text past the limit is ignored, and `Default:` is near the end of each section. Affected: `linger.ms` (both versions), `acks` (both versions), and `batch.size` (4.0).
- Give every chunk a stable unique ID and preserve its metadata.

## Milestone 3: Embeddings

- Load `all-MiniLM-L6-v2` once per run.
- Embed the document chunks and save the vectors under `data/processed/`, so a search loads them instead of recomputing them.
- Normalize vectors if you plan to use dot product as cosine similarity.
- Inspect vector dimensions and a few actual values.

## Milestone 4: Version-Aware Retrieval

- Accept a version and natural-language question in the terminal.
- Filter chunks by version before calculating similarity.
- Rank eligible chunks by cosine similarity and return top-K results with original text, similarity score, and source URL.
- Handle an unavailable version (for example `9.9`) by reporting that nothing was found, never by using another version.

## Milestone 5: Golden Set and Evaluation

- Create at least 10 questions across both versions.
- Label the expected setting and chunk ID from the official source **before** running the search.
- Calculate Hit@1 and Hit@5 from actual retrieval output.
- Save the real results and analyze an actual retrieval failure if one occurred. If none occurred, discuss the test set's coverage and difficulty, and what it does not prove.

## Milestone 6: Explain the Project

- Update the README with the actual setup and behavior you implemented.
- Record your own explanation of the architecture and trade-offs in `learning_notes.md`.
- Prepare to demonstrate a question, its retrieved evidence, and measured results. Discuss an actual failure if one occurred; otherwise explain the test set's coverage and difficulty.

## Later Scope

LLM answer generation with citations starts in Lesson 2, after the retrieval pipeline and evaluation are understood. FAISS is optional and not required before Lesson 2. UI, deployment, and cloud infrastructure are not part of the first phase.
