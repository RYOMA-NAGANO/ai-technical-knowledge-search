"""Load Kafka configuration sections and preserve their source metadata."""

import json
from pathlib import Path
from typing import Sequence


REQUIRED_FIELDS = ["version", "setting", "text", "source_url"]


def check_record(record: dict[str, str], path: Path) -> None:
    """Raise ValueError if a required field is missing, empty, or not a string."""
    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError(f"{path}: '{field}' must be a non-empty string in {record}")


def load_sections(source_paths: Sequence[Path]) -> list[dict[str, str]]:
    """Load JSON source files into one list of configuration-section records.

    Each file holds a list of records with the Kafka version, setting name,
    section text, and official source URL.
    """
    sections = []

    for path in source_paths:
        # Step 1: read the file as text, then turn the JSON into a Python list.
        file_text = path.read_text(encoding="utf-8")
        records = json.loads(file_text)

        # Step 2: check each record before accepting it.
        for record in records:
            check_record(record, path)
            sections.append(record)

    # Step 3: return the records from every file as one list.
    return sections
