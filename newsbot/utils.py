"""Pure, side-effect free helpers used by the News Bot.

Everything in this module can be imported and tested without a network
connection or a Telegram token.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from datetime import datetime
from typing import Any

#: Telegram refuses messages longer than this many UTF-8 characters.
TELEGRAM_MAX_MESSAGE_LENGTH = 4096

#: Appended to messages that had to be shortened.
TRUNCATION_SUFFIX = "\n\n... (تم اقتطاع الرسالة)"

#: Header used for every breaking-news message.
NEWS_HEADER = "🚨 **خبر عاجل** 🚨"

#: Footer used for every breaking-news message.
NEWS_FOOTER = "📺 الجزيرة مباشر"

#: Tracebacks longer than this are not attached to admin alerts.
MAX_TRACEBACK_LENGTH = 2000


def hash_news(text: str) -> str:
    """Return the MD5 digest used for duplicate detection.

    The digest is computed over the UTF-8 encoding of the exact text, so the
    same headline always maps to the same value across restarts.
    """
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def normalize_news_text(text: str | None) -> str | None:
    """Strip surrounding whitespace and return ``None`` for empty input."""
    if text is None:
        return None
    if not isinstance(text, str):
        return None
    stripped = text.strip()
    return stripped or None


def truncate_text(
    text: str,
    max_length: int = TELEGRAM_MAX_MESSAGE_LENGTH,
    suffix: str = TRUNCATION_SUFFIX,
) -> str:
    """Shorten ``text`` to at most ``max_length`` characters.

    The result always fits into ``max_length``; the suffix is dropped when the
    limit is too small to hold it.
    """
    if max_length <= 0:
        raise ValueError("max_length must be positive")
    if len(text) <= max_length:
        return text
    keep = max_length - len(suffix)
    if keep <= 0:
        return text[:max_length]
    return text[:keep] + suffix


def format_news(
    news_text: str,
    header: str = NEWS_HEADER,
    footer: str = NEWS_FOOTER,
    max_length: int = TELEGRAM_MAX_MESSAGE_LENGTH,
) -> str:
    """Wrap a raw headline into the Markdown message sent to subscribers."""
    body = normalize_news_text(news_text) or ""
    message = f"{header}\n\n{body}\n\n{footer}"
    return truncate_text(message, max_length=max_length)


def build_error_text(
    error_type: str,
    error_message: str,
    traceback_info: str = "",
    *,
    max_length: int = TELEGRAM_MAX_MESSAGE_LENGTH,
    max_traceback_length: int = MAX_TRACEBACK_LENGTH,
    timestamp: datetime | None = None,
) -> str:
    """Build the Markdown alert sent to the administrator on errors."""
    moment = timestamp or datetime.now()
    text = (
        "🚨 **خطأ في البوت** 🚨\n\n"
        f"📝 **نوع الخطأ:** `{error_type}`\n"
        f"💬 **رسالة الخطأ:** `{error_message}`\n"
        f"🕐 **الوقت:** `{moment.strftime('%Y-%m-%d %H:%M:%S')}`\n\n"
    )
    if traceback_info and len(traceback_info) < max_traceback_length:
        text += f"📋 **التفاصيل:**\n```\n{traceback_info}\n```"
    return truncate_text(text, max_length=max_length)


def extract_news_items(payload: Any) -> list[str]:
    """Extract the cleaned headlines from a GraphQL response payload.

    Malformed payloads (missing keys, non-list data, items without text) yield
    an empty list or are skipped, never an exception.
    """
    if not isinstance(payload, dict):
        return []
    data = payload.get("data")
    if not isinstance(data, dict):
        return []
    raw_items = data.get("tvBreakingNews")
    if not isinstance(raw_items, list):
        return []

    headlines: list[str] = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        headline = normalize_news_text(item.get("text"))
        if headline:
            headlines.append(headline)
    return headlines


def select_new_headlines(
    headlines: Iterable[str],
    seen_hashes: set[str] | frozenset[str],
) -> list[tuple[str, str]]:
    """Return ``(hash, headline)`` pairs that are not in ``seen_hashes`` yet.

    Duplicates inside ``headlines`` itself are also removed.
    """
    selected: list[tuple[str, str]] = []
    known = set(seen_hashes)
    for headline in headlines:
        cleaned = normalize_news_text(headline)
        if not cleaned:
            continue
        digest = hash_news(cleaned)
        if digest in known:
            continue
        known.add(digest)
        selected.append((digest, cleaned))
    return selected
