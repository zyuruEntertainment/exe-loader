import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "core", "python"), os.path.join(_ROOT, "interface")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from interface.cli.parser import main  # noqa: E402

__all__ = ["main"]