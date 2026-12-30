"""PyInstaller entry script for the compiled app.

``src/main.py`` uses package-relative imports, so it cannot be handed to
PyInstaller directly as a script; this shim imports it as a package and
runs ``main()`` -- with no arguments the exe opens the dashboard (see
``src.main.main``).

A demo build (``build_exe.py --label``) has ``DEMO_LABEL.txt`` beside the
exe; its text is appended to the version, which the dashboard shows in its
window title, so the variations can be told apart. Production builds have
no such file and are unchanged.
"""

import sys
from pathlib import Path

import src

if getattr(sys, "frozen", False):
    _label_file = Path(sys.executable).resolve().parent / "DEMO_LABEL.txt"
    if _label_file.is_file():
        _label = _label_file.read_text(encoding="utf-8").strip()
        if _label:
            src.__version__ = f"{src.__version__} - {_label}"

from src.main import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
