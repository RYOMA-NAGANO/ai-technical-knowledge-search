# AI Technical Knowledge Search

A command-line semantic search tool for Kafka's official producer configuration documentation. You choose a Kafka version and ask a question in English. The program returns the most relevant passages from **that version only**, with similarity scores and links to the official source.

This is phase 1 of a learning project. It covers retrieval only: it finds evidence but does not generate answers with an LLM.

## Why Version-Aware Search

Kafka behavior changes between versions. For example, the default value of `linger.ms` is `0` in Kafka 3.8 and `5` in Kafka 4.0. A passage can match the question well and still be wrong because it describes another version. This program therefore filters by version before it ranks anything.

## How It Works

```text
Indexing (run once)
  data/raw/*.json -> ingestion -> chunking -> embeddings -> data/processed/

Searching (every question)
  version + question -> keep only that version's chunks
                     -> embed the question
                     -> cosine similarity -> top 5 passages
                     -> their full sections with source links
```

| Module | What it does |
|---|---|
| `src/ingestion.py` | Loads the JSON source files and rejects records with missing or invalid fields |
| `src/chunking.py` | Keeps short sections whole and splits sections longer than 1,200 characters at line or sentence ends |
| `src/embedding.py` | Turns text into normalized 384-number vectors with `all-MiniLM-L6-v2`, and saves or loads the index |
| `src/retrieval.py` | Filters by version, then ranks the remaining chunks by cosine similarity |
| `src/sections.py` | Shows the full official section for each setting found |
| `src/setting_names.py` | Finds setting names in a question and checks whether the data covers them |
| `src/evaluation.py` | Checks the golden set labels and calculates Hit@K |
| `src/main.py` | Command-line entry point |

## Setup

The project was developed and run with Python 3.13 on Windows. No API key is needed.

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS or Linux (not tested):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The embedding model is downloaded the first time it is used, so the first run needs a network connection.

## Usage

Run all commands from the repository root.

### 1. Build the index

The generated index is not stored in Git, so build it before the first search:

```bash
python -m src.main --rebuild-index
```

```text
Sections: 16
Chunks: 21
Embedding matrix shape: (21, 384)
```

Run it again whenever the files in `data/raw/` or the chunking code change.

### 2. Search

```bash
python -m src.main
```

Enter a version and a question. Type `exit` to quit. Shortened example:

```text
Kafka version (or 'exit'): 4.0
English question (or 'exit'): what is default value of linger.ms

Closest sections. They may not answer your question.

1. score=0.5090, found by 4.0:linger.ms:2, 4.0:linger.ms:1
linger.ms
...
Default: 5
...
Source: https://kafka.apache.org/40/configuration/producer-configs/#producerconfigs_linger.ms
```

If the version is not in the index, the program says so and does not use another version:

```text
Not found: no documents for Kafka version '9.9'.
Available versions: 3.8, 4.0
```

### 3. Evaluate

```bash
python -m src.main --evaluate
```

This runs every question in `data/golden_set.json`, prints the top 5 results for each, and calculates the scores below.

### 4. Run the tests

```bash
python -m pytest
```

On every push, GitHub Actions runs the tests, builds the index, and runs `--evaluate`. A failed test stops the run. The evaluation only prints the scores, so compare them with the results below.

## Evaluation Results

Measured on 2026-12-27 with 10 questions, 5 for each version.

| Metric | By chunk ID (main score) | By setting name |
|---|---|---|
| Hit@1 | 60% (6/10) | 70% (7/10) |
| Hit@5 | 90% (9/10) | 100% (10/10) |

- **Hit@K** is the share of questions whose expected answer appears in the top K results.
- **By chunk ID** requires the exact passage labeled as the best evidence.
- **By setting name** accepts any passage about the correct setting. A gap between the two scores means the right setting was found, but not the labeled passage.

These numbers come from a small test. With only 10 questions, one question changes a score by 10 points. Each version has only 10 or 11 chunks, so Hit@5 is easy to achieve and Hit@1 is more informative. Most questions were drafted with AI assistance while reading the source text, so their wording may be closer to the documentation than real user questions.

## Known Limitations

- **Different wording lowers the ranking.** A question about making data "smaller" ranks `compression.type` 4th. Asking how to "compress" the data ranks it 1st.
- **Splitting can separate a setting from its key evidence.** In one test, `acks` part 1 ranked 2nd, while the labeled passage in part 2 ranked 6th. Search now shows the full section when any part is found, but Hit@K still measures the separate parts.
- **Some unanswerable questions still return results.** The minimum score (0.20, provisional) only blocks clearly unrelated questions. A question about a similar setting that is not in the corpus can still score high.
- **Chunk size is measured in characters, but the model limit is 256 tokens.** Check token counts again when adding settings.
- **Lower search scores do not fail the automatic checks.** GitHub Actions prints Hit@1 and Hit@5, but someone has to compare them.

See [`docs/learning_notes.md`](docs/learning_notes.md) for the full analysis.

## Question Files

| File | Questions | Purpose |
|---|---|---|
| `data/golden_set.json` | 10 | Measures retrieval with Hit@K. Also has reference answers. |
| `data/answer_set.json` | 18 | More questions with reference answers, for the LLM step |
| `data/unanswerable_set.json` | 12 | Questions the data cannot answer, for the LLM step |

Each reference answer has an `evidence` quote. A test checks that the quote is in the official text of the same version. The LLM step is not built yet, so the last two files have no scores. Their questions and all reference answers were drafted with AI assistance.

## Data and Sources

The corpus has 16 records: 8 producer settings for each of 2 Kafka versions. The settings are `linger.ms`, `batch.size`, `retries`, `acks`, `compression.type`, `request.timeout.ms`, `delivery.timeout.ms`, and `buffer.memory`.

- [Kafka 3.8 Producer Configuration](https://kafka.apache.org/38/generated/producer_config.html)
- [Kafka 4.0 Producer Configuration](https://kafka.apache.org/40/configuration/producer-configs/)

The wording in `data/raw/` is official; only HTML tags and layout whitespace were changed. Long sections are split during chunking, and each part repeats the setting name and default value.

## Learning Materials

Three standalone demos introduce the ideas behind the project. Their example passages are teaching paraphrases, not official Kafka text.

```bash
python examples/demo_01_embedding.py
python examples/demo_02_semantic_search.py
python examples/demo_03_version_filter.py
```

- [`docs/architecture.md`](docs/architecture.md): design notes and questions
- [`docs/milestones.md`](docs/milestones.md): development plan
- [`docs/learning_notes.md`](docs/learning_notes.md): results, problems, and decisions
- [`AGENTS.md`](AGENTS.md): how AI coding agents should help in this repository

## Status and Next Step

Phase 1 (ingestion, chunking, embeddings, version-aware retrieval, and evaluation) is working. The next step is to generate answers with an LLM, using the retrieved passages as cited evidence.
