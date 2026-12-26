# Development Milestones

Complete one milestone at a time. Before moving on, run the code you have and record what you observed.

## Milestone 1: Collect a Small, Verifiable Corpus

- Collect 10–20 Kafka producer configuration sections total across versions 3.8 and 4.0.
- Record version, setting name, source text, and official URL.
- Verify version-specific claims against the linked official page.

## Milestone 2: Ingestion and Chunking

- Choose a local format for saved source sections.
- Implement ingestion for that format.
- Split long sections without separating important setting names, values, or explanations.
- Give every chunk a stable unique ID and preserve its metadata.

## Milestone 3: Embeddings

- Load `all-MiniLM-L6-v2` once per run.
- Embed the document chunks and save or reuse the resulting vectors as appropriate for your design.
- Normalize vectors if you plan to use dot product as cosine similarity.
- Inspect vector dimensions and a few actual values.

## Milestone 4: Version-Aware Retrieval

- Accept a version and natural-language question in the terminal.
- Filter chunks by version before calculating similarity.
- Rank eligible chunks by cosine similarity and return top-K results with source URLs.
- Handle an unavailable version without silently using another version.

## Milestone 5: Golden Set and Evaluation

- Create at least 10 questions across both versions.
- Verify each expected setting and expected chunk ID against the official source.
- Calculate Hit@1 and Hit@5 from actual retrieval output.
- Save the real results and analyze an actual retrieval failure if one occurred. If none occurred, discuss the test set's coverage and difficulty, and what it does not prove.

## Milestone 6: Explain the Project

- Update the README with the actual setup and behavior you implemented.
- Record your own explanation of the architecture and trade-offs in `learning_notes.md`.
- Prepare to demonstrate a question, its retrieved evidence, and measured results. Discuss an actual failure if one occurred; otherwise explain the test set's coverage and difficulty.

## Later Scope

LLM answer generation with citations may be considered after the retrieval pipeline and evaluation are understood. UI, deployment, and cloud infrastructure are not part of the first phase.
