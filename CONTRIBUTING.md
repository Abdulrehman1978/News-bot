# Contributing to News Bot

Thank you for your interest in improving News Bot! This project welcomes bug
reports, feature ideas, documentation fixes and code contributions of any size.

Please take a few minutes to read this guide - it keeps the review process fast
and friendly for everyone.

## Code of Conduct

By participating in this project you agree to abide by our
[Code of Conduct](CODE_OF_CONDUCT.md). Please report unacceptable behaviour to
the maintainers through the contact channels listed there.

## Ways to contribute

- **Report a bug** - open an issue using the *Bug report* template.
- **Request a feature** - open an issue using the *Feature request* template.
- **Improve documentation** - typos, clearer setup steps and better examples are
  always valuable.
- **Write code** - bug fixes, new news sources, tests or packaging improvements.
- **Translate** - the bot speaks Arabic today; additional languages are welcome.

## Development setup

The project targets Python 3.10+ and uses [setuptools](https://setuptools.pypa.io/)
with a `pyproject.toml` (PEP 621).

```bash
# 1. Fork the repository on GitHub, then clone your fork
git clone https://github.com/<your-user>/News-bot.git
cd News-bot

# 2. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the package in editable mode with the dev tools
pip install -e ".[dev]"

# 4. Create your local configuration
cp .env.example .env             # then fill in BOT_TOKEN and ADMIN_USER_ID
```

You do **not** need a real bot token to work on the code base: the test suite and
`newsbot --help` run without any credentials.

## Running the checks

Every pull request must keep these commands green:

```bash
ruff check .     # linting and import order
pytest -ra       # unit tests (no network access needed)
python -m build  # packaging sanity check (optional but recommended)
```

If you change packaging metadata, verify the wheel in a clean environment:

```bash
python -m build
python -m venv /tmp/smoke && /tmp/smoke/bin/pip install dist/*.whl
/tmp/smoke/bin/newsbot --help
```

## Project layout

```text
newsbot/
  __init__.py    Public API: __version__ and run()
  __main__.py    Enables `python -m newsbot`
  app.py         Bot runtime: handlers, scheduler, SQLite storage, CLI parser
  config.py      Environment/.env configuration (Config, load_config)
  utils.py       Pure helpers (hashing, formatting, parsing) - easy to test
tests/           pytest suite mirroring the modules above
main_bot.py      Legacy entry point kept for existing deployments
```

Guidelines:

- Put logic that can be tested without Telegram or the network in `utils.py`.
- Read every setting through `newsbot.config` - never hardcode tokens, IDs or
  paths, and never commit real values.
- Keep handlers small: parse input, call a helper, reply. Wrap user-facing
  failures in a clear message and log the technical detail.

## Adding a news source

The feed parser lives in `RobustNewsBot.get_news_from_api()` and the payload
normalisation in `newsbot.utils.extract_news_items()`. When adding a source:

1. Keep the HTTP request isolated so it can be mocked in a test.
2. Normalise the response into a `list[str]` of plain headlines.
3. Add tests for both a valid and a malformed payload.

## Coding style

- Formatted for readability, 120 columns maximum.
- Type hints on public functions.
- Docstrings on modules, classes and non-trivial functions.
- No new runtime dependency unless it is clearly justified - add it to
  `pyproject.toml` *and* `requirements.txt`.

## Commit messages

We follow the [Conventional Commits](https://www.conventionalcommits.org/)
specification:

```text
feat: add Telegram channel allow-list
fix: retry publishing after flood control
test: cover malformed GraphQL payloads
docs: document the newsbot CLI flags
ci: run tests on Python 3.12
chore: bump ruff to 0.7
```

Use the imperative mood, keep the subject under ~72 characters and explain the
*why* in the body when it is not obvious.

## Pull request process

1. Create a topic branch from `main`: `git checkout -b feat/my-feature`.
2. Make focused commits; one logical change per commit is ideal.
3. Add or update tests for your change.
4. Run `ruff check .` and `pytest -ra` locally.
5. Open the pull request and fill in the template.
6. Address review comments by pushing follow-up commits (avoid force-pushes on
   shared branches).

A maintainer will review as soon as possible. Small, well-tested pull requests
are merged fastest.

## Reporting security issues

Please do **not** open a public issue for security problems - follow the
process described in [SECURITY.md](SECURITY.md).

## Questions

Not sure where to start? Open a discussion or an issue describing what you would
like to work on, and a maintainer will help you find the right entry point.
