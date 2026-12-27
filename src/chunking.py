"""Split configuration sections into searchable passages without losing context."""

import math
import re
from typing import Mapping, Sequence


def split_text(text: str, max_characters: int) -> list[str]:
    """Split text into similar-sized parts, only at line or sentence ends.

    Joining the parts gives back the original text. A single sentence longer
    than max_characters is kept whole.
    """
    # Cut after a newline, or after ". " when a capital letter follows.
    sentences = re.split(r"(?<=\n)|(?<=\. )(?=[A-Z])", text)

    # Aim for equal sizes so the last part is not just a few leftover words.
    part_count = math.ceil(len(text) / max_characters)
    target_size = len(text) / part_count

    parts = []
    current = ""
    for sentence in sentences:
        is_full = len(current) >= target_size
        is_too_long = len(current) + len(sentence) > max_characters
        if current and (is_full or is_too_long):
            parts.append(current)
            current = ""
        current += sentence
    parts.append(current)
    return parts


def split_section(section: Mapping[str, str], max_characters: int) -> list[str]:
    """Return the passage texts for one section."""
    text = section["text"]
    if len(text) <= max_characters:
        return [text]

    # Repeat the setting name and default value at the top of every part.
    lines = text.split("\n")
    default_line = next(line for line in lines if line.startswith("Default:"))
    header = f"{section['setting']}\n{default_line}\n"

    # lines[0] is the setting name, which the header already contains.
    body = "\n".join(line for line in lines[1:] if line != default_line)
    parts = split_text(body, max_characters - len(header))
    return [header + part.strip() for part in parts]


def chunk_sections(
    sections: Sequence[Mapping[str, str]], max_characters: int = 1200
) -> list[dict[str, str]]:
    """Create chunks while carrying version, setting, and source URL forward.

    A short section stays unchanged as one chunk. A long section is split, and
    each part starts with the setting name and default value. IDs look like
    "4.0:linger.ms:1", so adding another setting does not change existing IDs.
    """
    chunks = []
    for section in sections:
        passages = split_section(section, max_characters)
        for number, passage in enumerate(passages, start=1):
            chunks.append(
                {
                    "chunk_id": f"{section['version']}:{section['setting']}:{number}",
                    "version": section["version"],
                    "setting": section["setting"],
                    "text": passage,
                    "source_url": section["source_url"],
                }
            )
    return chunks
