"""News Bot - an automated Telegram breaking-news publisher.

The package exposes :data:`__version__` and :func:`run`, the entry point used by
both the ``newsbot`` console script and ``python -m newsbot``::

    import newsbot

    print(newsbot.__version__)
    newsbot.run(["--help"])
"""

from ._version import __version__
from .app import run

__all__ = ["__version__", "run"]
