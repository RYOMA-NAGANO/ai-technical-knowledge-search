# Architecture Notes

## Intended First-Phase Flow

```text
Official Kafka 3.8 / 4.0 configuration pages
    -> ingestion into section records
    -> chunking with version, setting, text, and source URL
    -> normalized embeddings for each chunk

Question + requested version
    -> metadata filter by version
    -> query embedding
    -> cosine similarity against eligible chunks
    -> descending sort and top-K results
    -> terminal output with source links
```

## Data Shape to Explore

Each chunk should have a stable unique ID and retain its provenance:

```python
{
    "chunk_id": "student-defined-stable-id",
    "version": "3.8",
    "setting": "linger.ms",
    "text": "Student-verified passage text",
    "source_url": "https://kafka.apache.org/38/generated/producer_config.html",
}
```

This is a suggested shape, not a prescribed implementation. The student should decide how IDs are created and explain the trade-offs. Keep source text accurate and distinguish copied source text from paraphrases.

## Design Questions

- What is the smallest useful document unit: a whole configuration section or smaller passages?
- Which metadata must be carried through every processing step?
- Why must version filtering happen before ranking?
- How will the program handle a version that has no ingested documents?
- How will retrieved chunk IDs be matched against the golden set?

Use the golden record's unique `question_id` to associate a query with its
retrieval results. Do not use question text alone as the lookup key: the same
wording can appear for multiple Kafka versions. Then compare the retrieved
unique chunk IDs with that record's verified `expected_chunk_id`.

No vector database, LLM generation, API server, or user interface is needed for this phase.
