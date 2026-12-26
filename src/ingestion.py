"""Load Kafka configuration sections and preserve their source metadata."""

from pathlib import Path
from typing import Sequence


def load_sections(source_paths: Sequence[Path]) -> list[dict[str, str]]:
    """Load source files into configuration-section records.

    Each record should preserve at least the Kafka version, setting name,
    section text, and official source URL. Decide and document the source file
    format before implementing this function.
    """
    # TODO: Parse the selected local source files and preserve their metadata.
    raise NotImplementedError
