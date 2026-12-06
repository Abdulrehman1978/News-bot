"""Tests for environment based configuration."""

import pytest

from newsbot.config import (
    DEFAULT_DB_PATH,
    DEFAULT_LOG_FILE,
    DEFAULT_POLL_INTERVAL,
    Config,
    ConfigError,
    load_config,
)


def test_defaults_when_environment_is_empty():
    config = Config.from_env({})
    assert config.bot_token == ""
    assert config.admin_user_id is None
    assert config.db_path == DEFAULT_DB_PATH
    assert config.poll_interval == DEFAULT_POLL_INTERVAL
    assert config.log_file == DEFAULT_LOG_FILE
    assert config.is_configured is False


def test_values_are_read_from_environment():
    config = Config.from_env(
        {
            "BOT_TOKEN": "  123:abc  ",
            "ADMIN_USER_ID": " 42 ",
            "DB_PATH": "/tmp/news.db",
            "POLL_INTERVAL": "15",
            "LOG_FILE": "custom.log",
        }
    )
    assert config.bot_token == "123:abc"
    assert config.admin_user_id == 42
    assert config.db_path == "/tmp/news.db"
    assert config.poll_interval == 15
    assert config.log_file == "custom.log"
    assert config.is_configured is True


def test_blank_values_fall_back_to_defaults():
    config = Config.from_env(
        {"BOT_TOKEN": "   ", "ADMIN_USER_ID": "", "DB_PATH": " ", "LOG_FILE": "  "}
    )
    assert config.bot_token == ""
    assert config.admin_user_id is None
    assert config.db_path == DEFAULT_DB_PATH
    assert config.log_file is None  # explicit empty LOG_FILE disables file logging


@pytest.mark.parametrize("value", ["abc", "12.5", "7139916921x"])
def test_invalid_admin_user_id_raises(value):
    with pytest.raises(ConfigError, match="ADMIN_USER_ID"):
        Config.from_env({"ADMIN_USER_ID": value})


@pytest.mark.parametrize("value", ["zero", "0", "-5"])
def test_invalid_poll_interval_raises(value):
    with pytest.raises(ConfigError, match="POLL_INTERVAL"):
        Config.from_env({"POLL_INTERVAL": value})


def test_with_overrides_replaces_only_given_fields():
    base = Config(bot_token="", admin_user_id=None, db_path="db.sqlite")
    overridden = base.with_overrides(bot_token="token", admin_user_id=7)
    assert overridden.bot_token == "token"
    assert overridden.admin_user_id == 7
    assert overridden.db_path == "db.sqlite"
    assert base.bot_token == ""  # original object is untouched
    assert base.with_overrides() is base


def test_load_config_uses_explicit_mapping_without_touching_files(tmp_path):
    config = load_config({"BOT_TOKEN": "from-mapping"}, env_file=tmp_path / "missing.env")
    assert config.bot_token == "from-mapping"


def test_load_config_reads_dotenv_file(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("BOT_TOKEN=from-dotenv\nADMIN_USER_ID=99\n", encoding="utf-8")
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    monkeypatch.delenv("ADMIN_USER_ID", raising=False)

    config = load_config(env_file=env_file)

    assert config.bot_token == "from-dotenv"
    assert config.admin_user_id == 99


def test_load_config_without_env_file_uses_environment(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "env-token")
    monkeypatch.setenv("ADMIN_USER_ID", "123")
    config = load_config(env_file="/nonexistent/.env")
    assert config.bot_token == "env-token"
    assert config.admin_user_id == 123
