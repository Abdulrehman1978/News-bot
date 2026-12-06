"""Runtime configuration for the News Bot.

All settings are read from environment variables (optionally seeded from a
``.env`` file with python-dotenv) so that no credentials live in the source
code.

Supported variables
-------------------
``BOT_TOKEN``
    Telegram Bot API token obtained from `@BotFather`. Required to run the bot.
``ADMIN_USER_ID``
    Numeric Telegram user ID of the bot owner. Optional; when it is missing the
    admin-only commands simply reject everybody.
``DB_PATH``
    Path of the SQLite database file (default: ``news_bot.db``).
``POLL_INTERVAL``
    Seconds between two checks of the news feed (default: ``60``).
``LOG_FILE``
    Optional log file path (default: ``bot.log``); set it to an empty string to
    disable file logging.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_DB_PATH = "news_bot.db"
DEFAULT_POLL_INTERVAL = 60
DEFAULT_LOG_FILE = "bot.log"
DEFAULT_ENV_FILE = ".env"

_ENV_VARS = ("BOT_TOKEN", "ADMIN_USER_ID", "DB_PATH", "POLL_INTERVAL", "LOG_FILE")


class ConfigError(ValueError):
    """Raised when an environment variable holds an invalid value."""


def _parse_int(value: str | None, name: str) -> int | None:
    """Parse an optional integer environment value.

    Empty or whitespace-only values are treated as "not set" and return
    ``None``. Anything that is not a base-10 integer raises :class:`ConfigError`.
    """
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return int(value, 10)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer, got {value!r}") from exc


@dataclass(frozen=True)


class Config:
    """Immutable snapshot of the bot configuration."""

    bot_token: str = ""
    admin_user_id: int | None = None
    db_path: str = DEFAULT_DB_PATH
    poll_interval: int = DEFAULT_POLL_INTERVAL
    log_file: str | None = DEFAULT_LOG_FILE

    @property
    def is_configured(self) -> bool:
        """Whether a bot token is available."""
        return bool(self.bot_token)

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Config:
        """Build a :class:`Config` from a mapping (defaults to ``os.environ``)."""
        source: Mapping[str, str] = os.environ if env is None else env

        poll_interval = _parse_int(source.get("POLL_INTERVAL"), "POLL_INTERVAL")
        if poll_interval is not None and poll_interval <= 0:
            raise ConfigError("POLL_INTERVAL must be a positive integer")

        # An explicit (even empty) LOG_FILE wins over the default; an empty
        # value disables file logging.
        log_file: str | None = DEFAULT_LOG_FILE
        if "LOG_FILE" in source:
            log_file = source["LOG_FILE"].strip() or None

        return cls(
            bot_token=(source.get("BOT_TOKEN") or "").strip(),
            admin_user_id=_parse_int(source.get("ADMIN_USER_ID"), "ADMIN_USER_ID"),
            db_path=(source.get("DB_PATH") or "").strip() or DEFAULT_DB_PATH,
            poll_interval=poll_interval or DEFAULT_POLL_INTERVAL,
            log_file=log_file,
        )

    def with_overrides(
        self,
        *,
        bot_token: str | None = None,
        admin_user_id: int | None = None,
        db_path: str | None = None,
    ) -> Config:
        """Return a copy with the given values replaced (``None`` keeps them)."""
        changes = {}
        if bot_token is not None:
            changes["bot_token"] = bot_token
        if admin_user_id is not None:
            changes["admin_user_id"] = admin_user_id
        if db_path is not None:
            changes["db_path"] = db_path
        return replace(self, **changes) if changes else self


def load_env_file(path: str | Path = DEFAULT_ENV_FILE) -> bool:
    """Load a ``.env`` file without overriding real environment variables.

    Returns ``True`` when the file existed and was loaded.
    """
    env_path = Path(path)
    if not env_path.is_file():
        return False
    load_dotenv(env_path, override=False)
    return True


def load_config(
    env: Mapping[str, str] | None = None,
    *,
    env_file: str | Path = DEFAULT_ENV_FILE,
) -> Config:
    """Load the configuration from a ``.env`` file and the environment.

    When ``env`` is given explicitly it is used as-is and no file is read,
    which keeps the function easy to test.
    """
    if env is None:
        load_env_file(env_file)
        return Config.from_env()
    return Config.from_env(env)
