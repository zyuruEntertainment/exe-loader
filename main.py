"""Entry point for the EXE Loader application."""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
for p in (ROOT, os.path.join(ROOT, "core", "python"), os.path.join(ROOT, "interface")):
    if p not in sys.path:
        sys.path.insert(0, p)

from interface.cli.parser import main as cli_main  # noqa: E402


def main():
    return cli_main()


if __name__ == "__main__":
    raise SystemExit(main())