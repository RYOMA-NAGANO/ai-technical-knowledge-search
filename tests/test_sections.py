"""Tests for src/sections.py."""

from src.sections import expand_to_sections


def make_section(version: str, setting: str) -> dict[str, str]:
    return {
        "version": version,
        "setting": setting,
        "text": f"Full {version} text of {setting}",
        "source_url": f"https://example.com/{version}/{setting}",
    }


def make_result(version: str, setting: str, number: int, score: float) -> dict:
    return {
        "chunk_id": f"{version}:{setting}:{number}",
        "version": version,
        "setting": setting,
        "text": "Only a part",
        "score": score,
    }


SECTIONS = [
    make_section("3.8", "acks"),
    make_section("4.0", "acks"),
    make_section("4.0", "retries"),
]


def test_one_chunk_returns_the_full_section_of_the_same_version():
    expanded = expand_to_sections([make_result("4.0", "acks", 2, 0.3)], SECTIONS)

    assert expanded == [
        {**make_section("4.0", "acks"), "score": 0.3, "chunk_ids": ["4.0:acks:2"]}
    ]


def test_chunks_of_one_section_are_merged_and_keep_the_best_rank():
    results = [
        make_result("4.0", "acks", 2, 0.5),
        make_result("4.0", "retries", 1, 0.4),
        make_result("4.0", "acks", 1, 0.1),
    ]

    expanded = expand_to_sections(results, SECTIONS)

    assert [section["setting"] for section in expanded] == ["acks", "retries"]
    assert expanded[0]["score"] == 0.5
    assert expanded[0]["chunk_ids"] == ["4.0:acks:2", "4.0:acks:1"]


def test_no_results_returns_no_sections():
    assert expand_to_sections([], SECTIONS) == []
