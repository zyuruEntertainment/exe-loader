"""EXE Loader package (convenience shim over core/ and interface/)."""

import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "core", "python"), os.path.join(_ROOT, "interface")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

__version__ = "0.1.0"