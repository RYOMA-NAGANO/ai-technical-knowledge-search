"""Split configuration sections into searchable passages without losing context."""

from typing import Mapping, Sequence


def chunk_sections(
    sections: Sequence[Mapping[str, str]], max_characters: int = 1200
) -> list[dict[str, str]]:
    """Create chunks while carrying version, setting, and source URL forward.

    Choose a simple splitting rule and inspect its output. Avoid separating a
    configuration name from the explanation or default value it describes.
    """
    # TODO: Split long sections and assign a stable, unique ID to each chunk.
    raise NotImplementedError
