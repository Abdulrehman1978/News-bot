"""Tests for the pure helpers in :mod:`newsbot.utils`."""

from datetime import datetime

import pytest

from newsbot.utils import (
    NEWS_FOOTER,
    NEWS_HEADER,
    TELEGRAM_MAX_MESSAGE_LENGTH,
    TRUNCATION_SUFFIX,
    build_error_text,
    extract_news_items,
    format_news,
    hash_news,
    normalize_news_text,
    select_new_headlines,
    truncate_text,
)


def test_hash_news_is_deterministic_md5():
    headline = "عاجل: افتتاح المؤتمر الدولي"
    assert hash_news(headline) == hash_news(headline)
    # MD5 of the UTF-8 encoding, 32 lowercase hex characters.
    assert hash_news("hello") == "5d41402abc4b2a76b9719d911017c592"
    assert len(hash_news(headline)) == 32


def test_hash_news_differs_for_different_text():
    assert hash_news("خبر أول") != hash_news("خبر ثاني")
    # Whitespace matters: hashing is done on the exact text.
    assert hash_news("news") != hash_news("news ")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  headline  ", "headline"),
        ("\n\t", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_news_text(raw, expected):
    assert normalize_news_text(raw) == expected


def test_format_news_wraps_headline_in_header_and_footer():
    message = format_news("  خبر تجريبي  ")
    assert message.startswith(NEWS_HEADER)
    assert message.endswith(NEWS_FOOTER)
    assert "خبر تجريبي" in message
    assert "  خبر تجريبي  " not in message


def test_format_news_truncates_to_telegram_limit():
    message = format_news("أ" * 10_000)
    assert len(message) <= TELEGRAM_MAX_MESSAGE_LENGTH
    assert message.endswith(TRUNCATION_SUFFIX)


def test_truncate_text_keeps_short_text_untouched():
    assert truncate_text("short", max_length=10) == "short"
    assert truncate_text("exactly10!", max_length=10) == "exactly10!"


def test_truncate_text_respects_limit_and_suffix():
    result = truncate_text("x" * 50, max_length=20, suffix="...")
    assert result == "x" * 17 + "..."
    assert len(result) == 20


def test_truncate_text_with_tiny_limit_returns_prefix():
    assert truncate_text("abcdef", max_length=3, suffix="...") == "abc"
    with pytest.raises(ValueError):
        truncate_text("abc", max_length=0)


def test_extract_news_items_skips_malformed_entries():
    payload = {
        "data": {
            "tvBreakingNews": [
                {"text": "  خبر أول  ", "createdAt": "2024-01-01"},
                {"text": "   "},
                {"createdAt": "2024-01-02"},
                "not-a-dict",
                {"text": "خبر ثانٍ"},
            ]
        }
    }
    assert extract_news_items(payload) == ["خبر أول", "خبر ثانٍ"]


@pytest.mark.parametrize(
    "payload",
    [
        None,
        {},
        {"data": None},
        {"data": {}},
        {"data": {"tvBreakingNews": None}},
        {"data": {"tvBreakingNews": "oops"}},
        {"errors": [{"message": "boom"}]},
    ],
)
def test_extract_news_items_handles_invalid_payloads(payload):
    assert extract_news_items(payload) == []


def test_select_new_headlines_skips_seen_and_in_batch_duplicates():
    seen = {hash_news("already published")}
    headlines = [
        "fresh headline",
        "  fresh headline  ",
        "already published",
        "",
        "another fresh one",
    ]
    selected = select_new_headlines(headlines, seen)
    assert selected == [
        (hash_news("fresh headline"), "fresh headline"),
        (hash_news("another fresh one"), "another fresh one"),
    ]
    # The input set is never mutated.
    assert seen == {hash_news("already published")}


def test_select_new_headlines_without_history_keeps_unique_items():
    selected = select_new_headlines(["a", "b", "a"], set())
    assert [text for _, text in selected] == ["a", "b"]


def test_build_error_text_includes_type_message_and_timestamp():
    text = build_error_text(
        "API Error",
        "connection reset",
        "Traceback ...",
        timestamp=datetime(2024, 5, 6, 7, 8, 9),
    )
    assert "API Error" in text
    assert "connection reset" in text
    assert "2024-05-06 07:08:09" in text
    assert "Traceback ..." in text


def test_build_error_text_drops_huge_tracebacks():
    text = build_error_text("Error", "boom", "x" * 5000)
    assert "x" * 5000 not in text
    assert "التفاصيل" not in text


def test_build_error_text_is_truncated_to_limit():
    text = build_error_text("Error", "boom", "y" * 1900, max_length=200)
    assert len(text) <= 200
    assert text.endswith(TRUNCATION_SUFFIX)
