"""Tests for src/ingestion.py."""

import json

import pytest

from src.ingestion import load_sections


RECORD = {
    "version": "4.0",
    "setting": "acks",
    "text": "acks\nDefault: all",
    "source_url": "https://example.com/acks",
}


def test_records_from_all_files_are_loaded_unchanged(tmp_path):
    other = {**RECORD, "version": "3.8"}
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    first.write_text(json.dumps([RECORD]), encoding="utf-8")
    second.write_text(json.dumps([other]), encoding="utf-8")

    assert load_sections([first, second]) == [RECORD, other]


@pytest.mark.parametrize("field", ["version", "setting", "text", "source_url"])
def test_missing_or_empty_field_is_rejected(tmp_path, field):
    path = tmp_path / "bad.json"
    missing = {key: value for key, value in RECORD.items() if key != field}

    for bad_record in [missing, {**RECORD, field: "  "}]:
        path.write_text(json.dumps([bad_record]), encoding="utf-8")
        with pytest.raises(ValueError, match=field):
            load_sections([path])
