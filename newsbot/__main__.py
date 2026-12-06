"""Allow running the bot with ``python -m newsbot``."""

import sys

from .app import run

if __name__ == "__main__":
    sys.exit(run())
