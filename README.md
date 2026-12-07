# 📡 News Bot - Automated Telegram News Publisher

[![PyPI version](https://img.shields.io/pypi/v/newsbot-tg.svg)](https://pypi.org/project/newsbot-tg/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/newsbot-tg.svg)](https://pypi.org/project/newsbot-tg/)
[![CI](https://github.com/abodjmal2004/News-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/abodjmal2004/News-bot/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Downloads](https://img.shields.io/pypi/dm/newsbot-tg.svg)](https://pypi.org/project/newsbot-tg/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Telegram](https://img.shields.io/badge/Bot-Telegram-blue.svg)](https://core.telegram.org/bots)
[![Framework](https://img.shields.io/badge/Framework-python--telegram--bot-green.svg)](https://python-telegram-bot.org/)
[![Database](https://img.shields.io/badge/Database-SQLite3-lightgrey.svg)](https://www.sqlite.org/)

An advanced, robust, and automated Telegram bot designed to fetch breaking news from live feeds (GraphQL APIs) and instantly broadcast them across multiple Telegram channels and groups. Built with **Python**, **Asyncio**, and **SQLite**, and distributed as the installable `newsbot-tg` package.

---

## ✨ Key Features

- **⚡ Real-time Breaking News:** Automatically polls GraphQL endpoints (e.g., Al Jazeera Mubasher) for breaking news updates.
- **📢 Multi-Channel Broadcasting:** Broadcast news effortlessly across multiple channels and groups simultaneously.
- **🛡 Robust Error Handling & Recovery:** Built-in auto-retry mechanisms for network errors, rate limits (Flood control), and database integrity.
- **🔔 Admin Alert System:** Automatically notifies the administrator in case of critical API or runtime errors.
- **🗄 SQLite Persistence:** Ensures no duplicate news are ever published using MD5 hashing and local storage.
- **⚙️ Complete Control Panel:** Interactive management dashboard for administrators to monitor stats, add/remove channels, and manage bot settings.
- **📦 Installable Package:** `pip install newsbot-tg` gives you a `newsbot` CLI, a `python -m newsbot` module and a small, testable API.

---

## 🛠 Tech Stack

- **Language:** Python 3.10+
- **Bot Framework:** [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)
- **Database:** SQLite3 (Zero-configuration persistent storage)
- **Networking:** `requests` & `aiohttp` for asynchronous and synchronous API requests
- **Concurrency:** `asyncio` for non-blocking task scheduling and broadcasting
- **Tooling:** `ruff` (lint), `pytest` (tests), `build` + `twine` (packaging)

---

## 📦 Install as a package

The bot is published on PyPI as **`newsbot-tg`**:

```bash
pip install newsbot-tg
```

Configure it through environment variables (or a `.env` file in the working directory):

```bash
export BOT_TOKEN="123456789:AAExampleTokenReplaceMe"
export ADMIN_USER_ID=000000000
```

Then start it with the console script:

```bash
newsbot
```

…or as a module:

```bash
python -m newsbot
```

Useful CLI options:

```bash
newsbot --help          # show every option
newsbot --version       # print the installed version
newsbot --token ... --admin-id 123456789 --db-path /var/lib/newsbot/news.db
newsbot --log-level DEBUG --log-file ""
```

| Option | Environment variable | Default | Description |
| --- | --- | --- | --- |
| `--token` | `BOT_TOKEN` | *(required)* | Telegram bot token from [@BotFather](https://t.me/BotFather) |
| `--admin-id` | `ADMIN_USER_ID` | *(unset)* | Telegram user ID allowed to use the admin panel |
| `--db-path` | `DB_PATH` | `news_bot.db` | SQLite database file |
| `--env-file` | - | `.env` | dotenv file to load before reading the environment |
| `--log-level` | - | `INFO` | Logging verbosity |
| `--log-file` | `LOG_FILE` | `bot.log` | Log file; empty string logs to stdout only |

Command line arguments take precedence over environment variables, which take precedence over `.env` values.

### Use it as a library

```python
import newsbot

print(newsbot.__version__)   # "1.0.0"
newsbot.run()                # starts the bot (reads the environment)
```

The pure helpers are importable on their own, for example:

```python
from newsbot.utils import format_news, hash_news, truncate_text

print(hash_news("breaking headline"))  # duplicate-detection key
```

---

## 🚀 Installation & Setup (from source)

### 1. Clone the Repository
```bash
git clone https://github.com/abodjmal2004/News-bot.git
cd News-bot
```

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -e ".[dev]"         # or: pip install -r requirements.txt
```

### 3. Configure Credentials
Copy the example file and fill in your own values - nothing is hardcoded in the source anymore:
```bash
cp .env.example .env
```
```dotenv
BOT_TOKEN=123456789:AAExampleTokenReplaceMe
ADMIN_USER_ID=000000000
DB_PATH=news_bot.db
```

### 4. Run the Bot
```bash
python main_bot.py              # legacy entry point, still supported
# or
newsbot
# or
python -m newsbot
```

### Run with Docker Compose

Copy `.env.example` to `.env` and set your real `BOT_TOKEN` and `ADMIN_USER_ID` there. The Compose setup builds a minimal Python 3.12 image, runs the bot as an unprivileged user, and stores the SQLite database and log in a named volume:

```bash
docker compose up --build -d
docker compose logs -f newsbot
```

The database remains in the `newsbot-data` volume when the container is replaced. Stop the service with `docker compose down`; keep the volume to preserve bot state. The `.dockerignore` excludes `.env` files and local database files from the build context.

---

## 🧪 Development & Testing

```bash
pip install -e ".[dev]"
ruff check .     # lint
pytest -ra       # unit tests, no bot token or network required
python -m build  # build sdist + wheel into dist/
```

The test suite covers duplicate-detection hashing, message formatting and truncation, GraphQL payload parsing, configuration parsing and the CLI entry points.

---

## 📂 Project structure

```text
News-bot/
├── newsbot/
│   ├── __init__.py          # Public API: __version__, run()
│   ├── __main__.py          # `python -m newsbot`
│   ├── app.py               # Bot runtime: handlers, scheduler, SQLite, CLI
│   ├── config.py            # Environment/.env configuration
│   ├── utils.py             # Pure helpers (hashing, formatting, parsing)
│   └── _version.py          # Single source of the version number
├── tests/                   # pytest suite (utils, config, CLI)
├── .github/
│   ├── workflows/ci.yml     # Ruff + pytest (3.10-3.12) + build on push/PR
│   ├── ISSUE_TEMPLATE/      # Bug report and feature request forms
│   └── PULL_REQUEST_TEMPLATE.md
├── main_bot.py              # Backward-compatible entry point
├── pyproject.toml           # PEP 621 metadata, ruff and pytest config
├── requirements.txt         # Runtime dependencies
├── .env.example             # Template for local configuration
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── LICENSE                  # MIT
```

---

## 🔒 Security & Privacy
This bot keeps administrative controls strictly secured by verifying the `ADMIN_USER_ID` for all sensitive commands. Never expose your bot token publicly: the configuration is read from the environment, `.env` files and databases are ignored by git, and `.env.example` only contains placeholders. To report a vulnerability, follow [SECURITY.md](SECURITY.md).

---

## 🤝 Contributing

Contributions of all kinds are welcome - bug reports, feature ideas, documentation and code.

1. Fork the repository and create a topic branch (`git checkout -b feat/my-feature`).
2. Install the dev dependencies: `pip install -e ".[dev]"`.
3. Make your change, add tests, and run `ruff check .` plus `pytest -ra`.
4. Open a pull request using the provided template.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow (project layout, news-source guidelines, commit conventions) and our [Code of Conduct](CODE_OF_CONDUCT.md). Looking for a starting point? Issues labelled `good first issue` are a good place to begin.

---

## 👨‍💻 Developer

**Abd Alrahman Shohada** — Software Developer & Computer Science Graduate  
Passionate about building modern applications, clean architecture, automation, and smooth user experiences. Based in Gaza, Palestine.

### 🌐 Connect With Me
[![Telegram](https://img.shields.io/badge/Telegram-Contact-blue?logo=telegram)](https://t.me/xw_25aa)
[![Instagram](https://img.shields.io/badge/Instagram-Follow-E4405F?logo=instagram&logoColor=white)](https://instagram.com/xw_.0)
[![GitHub](https://img.shields.io/badge/GitHub-abodjmal2004-black?logo=github)](https://github.com/abodjmal2004)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Abod%20Jamal-blue?logo=linkedin)](https://www.linkedin.com/in/abod-jamal-dev/)

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
<p align="center">
  Developed with ❤️ for Automated News Delivery.
</p>
