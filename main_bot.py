"""Backward-compatible entry point.

The bot now lives in the :mod:`newsbot` package so that it can be installed and
used as a library or a command line tool::

    pip install newsbot-tg
    newsbot

This module is kept so that the historical ``python main_bot.py`` command keeps
working for existing deployments.
"""

import sys

from newsbot import run

if __name__ == "__main__":
    sys.exit(run())
