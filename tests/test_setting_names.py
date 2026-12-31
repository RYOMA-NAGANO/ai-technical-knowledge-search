"""Tests for src/setting_names.py."""

from src.setting_names import check_coverage, find_setting_names


CHUNKS = [
    {
        "setting": "buffer.memory",
        "text": "buffer.memory\nThe producer will block for max.block.ms.",
    },
    {
        "setting": "request.timeout.ms",
        "text": "request.timeout.ms\nHow long the client waits.",
    },
]


def test_different_spellings_give_the_official_name():
    for spelling in ["linger.ms", "linger_ms", "LINGER_MS_CONFIG"]:
        assert find_setting_names(f"What is {spelling}?") == ["linger.ms"]


def test_ordinary_words_are_not_setting_names():
    assert find_setting_names("How do I configure SSL, e.g. for a producer?") == []


def test_coverage_has_three_outcomes():
    assert check_coverage("buffer.memory", CHUNKS) == "section"
    assert check_coverage("max.block.ms", CHUNKS) == "mentioned"
    assert check_coverage("session.timeout.ms", CHUNKS) == "missing"


def test_part_of_a_longer_name_does_not_count():
    assert check_coverage("timeout.ms", CHUNKS) == "missing"
