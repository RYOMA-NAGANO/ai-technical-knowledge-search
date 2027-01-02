"""Command-line entry point for the student-built search application."""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping, Sequence

import numpy as np
from sentence_transformers import SentenceTransformer

from src.chunking import chunk_sections
from src.embedding import embed_texts, load_index, load_model, save_index
from src.evaluation import check_golden_set, hit_rate_at_k
from src.evidence import CITATION_PATTERN, build_evidence
from src.generation import LLM_NAME, LLM_OPTIONS, answer_question, generate
from src.ingestion import load_sections
from src.retrieval import retrieve
from src.sections import expand_to_sections
from src.setting_names import check_coverage, find_setting_names


RAW_FOLDER = Path("data/raw")
INDEX_FOLDER = Path("data/processed")
GOLDEN_SET_PATH = Path("data/golden_set.json")
TRACE_PATH = Path("data/processed/traces.jsonl")

# Only blocks clearly unrelated questions. This is a provisional value for the
# current model and chunks; measure it again if either one changes.
MIN_SCORE = 0.20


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


def index_exists() -> bool:
    """Return whether the index was built. If not, print how to build it."""
    if (INDEX_FOLDER / "embeddings.npy").exists():
        return True
    print("No index found. Run: python -m src.main --rebuild-index")
    return False


def read_questions() -> Iterator[tuple[str, str]]:
    """Yield each version and question until the user types 'exit'."""
    while True:
        version = input("\nKafka version (or 'exit'): ").strip()
        if version.lower() == "exit":
            return
        question = input("English question (or 'exit'): ").strip()
        if question.lower() == "exit":
            return
        if not question:
            print("Question cannot be empty.")
            continue
        yield version, question


def search() -> None:
    """Show the closest sections for each question, without an LLM."""
    if not index_exists():
        return

    chunks, embeddings = load_index(INDEX_FOLDER)
    sections = load_sections(sorted(RAW_FOLDER.glob("*.json")))
    model = load_model()
    available_versions = sorted({chunk["version"] for chunk in chunks})

    for version, query in read_questions():
        results = retrieve(query, version, chunks, embeddings, model)
        if not results:
            print(f"Not found: no documents for Kafka version '{version}'.")
            print("Available versions:", ", ".join(available_versions))
            continue

        # Only give a hint: a dotted word such as node.js may not be a setting.
        version_chunks = [chunk for chunk in chunks if chunk["version"] == version]
        for name in find_setting_names(query):
            coverage = check_coverage(name, version_chunks)
            if coverage == "mentioned":
                print(
                    f"[Data check] '{name}' has no section of its own in the Kafka "
                    f"{version} data. Other sections only mention it."
                )
            elif coverage == "missing":
                print(f"[Data check] '{name}' does not appear in the Kafka {version} data.")

        # Results are sorted, so the first one has the highest score.
        best_score = results[0]["score"]
        if best_score < MIN_SCORE:
            print(
                f"No relevant passages found "
                f"(best score {best_score:.4f}, minimum {MIN_SCORE:.2f})."
            )
            continue

        print("\nClosest sections. They may not answer your question.")
        for rank, section in enumerate(expand_to_sections(results, sections), start=1):
            found_by = ", ".join(section["chunk_ids"])
            print(f"\n{rank}. score={section['score']:.4f}, found by {found_by}")
            print(section["text"])
            print(f"Source: {section['source_url']}")


def get_answer(
    question: str,
    version: str,
    chunks: Sequence[Mapping[str, str]],
    embeddings: np.ndarray,
    model: SentenceTransformer,
    ask_llm: Callable[[list[dict[str, str]]], str] = generate,
) -> dict[str, Any]:
    """Retrieve evidence, ask the LLM, and return a record of every step."""
    start = time.perf_counter()
    results = retrieve(question, version, chunks, embeddings, model)
    retrieval_seconds = time.perf_counter() - start
    # Keep the ranking even if the minimum score rejects it below.
    retrieved = [
        {"chunk_id": result["chunk_id"], "score": result["score"]} for result in results
    ]

    # Clearly unrelated passages are not evidence, so the LLM is not asked.
    if results and results[0]["score"] < MIN_SCORE:
        results = []
    evidence = build_evidence(results)
    return {
        "question": question,
        "version": version,
        "retrieved": retrieved,
        "retrieval_seconds": retrieval_seconds,
        "evidence": evidence,
        "llm": {"model": LLM_NAME, **LLM_OPTIONS},
        **answer_question(question, version, evidence, ask_llm),
    }


def find_cited_ids(answer: str | None) -> list[str]:
    """Return each cited evidence ID once, in order."""
    # dict.fromkeys removes repeated IDs but keeps their order.
    return list(dict.fromkeys(CITATION_PATTERN.findall(answer or "")))


def format_result(result: Mapping[str, Any]) -> str:
    """Return the text to show the user. Only a checked answer is shown."""
    if result["status"] == "refused":
        return "Not enough evidence in the Kafka documents to answer this question."
    if result["status"] == "invalid":
        reasons = "; ".join(result["problems"])
        return f"No valid answer. The LLM's reply broke the citation rules: {reasons}"
    if result["status"] == "error":
        return f"Error: {'; '.join(result['problems'])}"

    lines = [result["answer"], "", "Sources:"]
    for evidence_id in find_cited_ids(result["answer"]):
        item = result["evidence"][evidence_id]
        lines.append(f"[{evidence_id}] {item['chunk_id']} {item['source_url']}")
    return "\n".join(lines)


def format_debug(result: Mapping[str, Any]) -> str:
    """Return what happened at each step, for finding the cause of a bad answer."""
    evidence_ids = {item["chunk_id"]: key for key, item in result["evidence"].items()}
    lines = ["--- Debug: retrieved chunks ---"]
    for rank, item in enumerate(result["retrieved"], start=1):
        label = evidence_ids.get(item["chunk_id"], "not sent to the LLM")
        lines.append(f"{rank}. {item['chunk_id']} ({item['score']:.4f}) {label}")

    if result["messages"] is None:
        lines.append("--- Debug: the LLM was not asked ---")
    else:
        for message in result["messages"]:
            lines += [f"--- Debug: LLM input ({message['role']}) ---", message["content"]]
        lines += ["--- Debug: LLM raw output ---", str(result["answer"])]
        cited = ", ".join(find_cited_ids(result["answer"])) or "none"
        lines.append(f"--- Debug: cited {cited} ---")

    times = f"retrieval {result['retrieval_seconds']:.2f} s"
    if result["llm_seconds"] is not None:
        times += f", LLM {result['llm_seconds']:.2f} s"
    lines.append(f"--- Debug: {times} ---")
    return "\n".join(lines)


def save_trace(result: Mapping[str, Any], path: Path) -> None:
    """Add one question's record to the file, as one line of JSON."""
    record = {"time": datetime.now().isoformat(timespec="seconds"), **result}
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def ask(debug: bool = False) -> None:
    """Answer each question with the LLM, using only retrieved evidence."""
    if not index_exists():
        return

    chunks, embeddings = load_index(INDEX_FOLDER)
    model = load_model()
    available_versions = sorted({chunk["version"] for chunk in chunks})

    for version, question in read_questions():
        if version not in available_versions:
            print(f"Kafka version '{version}' is not supported.")
            print("Available versions:", ", ".join(available_versions))
            continue
        result = get_answer(question, version, chunks, embeddings, model)
        if debug:
            print(f"\n{format_debug(result)}")
            save_trace(result, TRACE_PATH)
            print(f"Saved to: {TRACE_PATH}")
        print(f"\n[{result['status']}]")
        print(format_result(result))


def evaluate() -> None:
    """Search every golden-set question and print the actual Hit@1 and Hit@5."""
    if not index_exists():
        return

    golden_set = json.loads(GOLDEN_SET_PATH.read_text(encoding="utf-8"))
    chunks, embeddings = load_index(INDEX_FOLDER)
    check_golden_set(golden_set, chunks)
    model = load_model()

    chunk_ids = {}
    settings = {}
    for item in golden_set:
        results = retrieve(
            item["question"], item["version"], chunks, embeddings, model, top_k=5
        )
        question_id = item["question_id"]
        chunk_ids[question_id] = [result["chunk_id"] for result in results]
        settings[question_id] = [result["setting"] for result in results]

        print(f"\n{question_id}: {item['question']}")
        print(f"  Expected: {item['expected_chunk_id']}")
        for rank, result in enumerate(results, start=1):
            mark = " <-- expected" if result["chunk_id"] == item["expected_chunk_id"] else ""
            print(f"  {rank}. {result['chunk_id']} ({result['score']:.4f}){mark}")

    print(f"\nQuestions: {len(golden_set)}")
    for k in (1, 5):
        by_chunk = hit_rate_at_k(golden_set, chunk_ids, k)
        by_setting = hit_rate_at_k(golden_set, settings, k, "expected_setting")
        print(f"Hit@{k}: by chunk ID {by_chunk:.1%} | by setting {by_setting:.1%}")


def main() -> None:
    """Run the command selected on the command line."""
    parser = argparse.ArgumentParser(description="Search Kafka producer settings.")
    parser.add_argument(
        "--rebuild-index",
        action="store_true",
        help="regenerate chunks and embeddings from data/raw",
    )
    parser.add_argument(
        "--evaluate",
        action="store_true",
        help="calculate Hit@1 and Hit@5 on data/golden_set.json",
    )
    parser.add_argument(
        "--ask",
        action="store_true",
        help="answer questions with a local LLM (needs Ollama)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="with --ask: show every step and save it to data/processed/traces.jsonl",
    )
    args = parser.parse_args()
    if args.debug and not args.ask:
        parser.error("--debug only works with --ask")

    if args.rebuild_index:
        rebuild_index()
        return

    if args.evaluate:
        evaluate()
        return

    if args.ask:
        ask(args.debug)
        return

    search()


if __name__ == "__main__":
    main()
