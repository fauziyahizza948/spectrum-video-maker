"""Top-level launcher.

Allows running the application from a source checkout via:

    python loop_studio/main.py

or, after installation via pyproject, via the ``ai-loop-studio`` entry point.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make the package importable when running from a fresh checkout.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from loop_studio.app import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
