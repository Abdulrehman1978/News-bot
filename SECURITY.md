# Security Policy

## Supported versions

Security fixes are provided for the latest released version on PyPI and for the
`main` branch.

| Version | Supported |
| ------- | --------- |
| 1.x     | Yes       |
| < 1.0   | No        |

## Reporting a vulnerability

**Please do not report security vulnerabilities through public GitHub issues,
discussions or pull requests.**

Use GitHub's private vulnerability reporting instead:

1. Go to the [Security tab](https://github.com/abodjmal2004/News-bot/security)
   of the repository.
2. Click **Report a vulnerability**.
3. Describe the issue with enough detail to reproduce it.

If private reporting is unavailable, contact the maintainer privately through
the channels listed on their GitHub profile
([@abodjmal2004](https://github.com/abodjmal2004)).

Please include, when possible:

- The affected version (`newsbot --version`) and Python version
- A description of the impact and attack scenario
- Steps to reproduce or a proof of concept
- Any suggested fix

## What to expect

- We aim to acknowledge reports within 7 days.
- We will keep you informed while we investigate and prepare a fix.
- Once a fix is released, we will credit you in the release notes unless you ask
  to stay anonymous.

## Scope

This project is a Telegram bot that runs on the operator's own machine. The
following are in scope:

- Remote code execution, command injection or path traversal in the bot
- Authentication or authorisation bypass of the admin panel
  (`ADMIN_USER_ID` checks)
- SQL injection in the SQLite storage layer
- Leaks of the bot token or other secrets through logs or error messages
- Dependency vulnerabilities that can be triggered by normal bot usage

The following are generally out of scope:

- Issues that require the attacker to already control the server or the
  operator's `.env` file
- Abuse of a *deliberately* misconfigured bot (for example a bot given to an
  untrusted admin)
- Denial of service caused by upstream news APIs

## Security best practices for operators

- Never commit your `.env` file, `bot.log` or SQLite database - they are ignored
  by `.gitignore` for a reason.
- Restrict who can run the bot: the admin commands are protected only by the
  numeric `ADMIN_USER_ID` comparison.
- Run the bot as an unprivileged user and keep `python-telegram-bot` and the
  other dependencies up to date.
- If a token leaks, revoke it immediately with `@BotFather` (`/revoke`) and issue
  a new one.
- Prefer keeping the database on a disk that is only readable by the bot user.
