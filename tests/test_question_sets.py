"""Check the question files in data/ against the official source text."""

import json
from pathlib import Path

import pytest

from src.chunking import chunk_sections
from src.evaluation import check_golden_set
from src.ingestion import load_sections


DATA = Path(__file__).parent.parent / "data"


def load_questions(name: str) -> list[dict]:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


SECTIONS = load_sections(sorted((DATA / "raw").glob("*.json")))
TEXT = {(s["version"], s["setting"]): s["text"] for s in SECTIONS}
GOLDEN = load_questions("golden_set.json")
ANSWERS = load_questions("answer_set.json")
UNANSWERABLE = load_questions("unanswerable_set.json")


def test_golden_labels_exist_in_the_current_chunks():
    check_golden_set(GOLDEN, chunk_sections(SECTIONS))


def test_question_ids_are_unique_in_all_files():
    ids = [item["question_id"] for item in GOLDEN + ANSWERS + UNANSWERABLE]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("item", GOLDEN + ANSWERS, ids=lambda item: item["question_id"])
def test_evidence_is_exact_source_text_of_the_same_version(item):
    settings = item.get("expected_settings") or [item["expected_setting"]]
    texts = [TEXT[(item["version"], setting)] for setting in settings]

    assert item["expected_answer"].strip()
    assert item["evidence"]
    for quote in item["evidence"]:
        assert any(quote in text for text in texts), quote


def test_unanswerable_questions_give_a_reason_and_no_answer():
    versions = {version for version, _ in TEXT}
    for item in UNANSWERABLE:
        assert item["version"] in versions
        assert item["reason"].strip()
        assert "expected_answer" not in item
