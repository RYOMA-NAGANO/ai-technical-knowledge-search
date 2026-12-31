"""Tests for src/chunking.py."""

from src.chunking import chunk_sections


def make_section(text: str) -> dict[str, str]:
    """Build one section record. Only the text differs between tests."""
    return {
        "version": "4.0",
        "setting": "linger.ms",
        "text": text,
        "source_url": "https://example.com/linger.ms",
    }


def test_short_section_stays_one_unchanged_chunk():
    section = make_section("linger.ms\nA short description.\nDefault: 5")

    chunks = chunk_sections([section])

    # The chunk is the original record plus an ID; nothing else changes.
    assert chunks == [{"chunk_id": "4.0:linger.ms:1", **section}]


def test_long_section_repeats_setting_name_and_default():
    text = "linger.ms\n" + "This is a sentence. " * 100 + "\nDefault: 5"

    chunks = chunk_sections([make_section(text)], max_characters=1200)

    assert len(chunks) > 1
    for chunk in chunks:
        assert chunk["text"].startswith("linger.ms\nDefault: 5\n")
        assert len(chunk["text"]) <= 1200
