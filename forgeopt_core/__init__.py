"""Real reactive replanning core built directly on ogc2026/baseline."""

import os
import sys

_BASELINE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "ogc2026", "baseline")
)
if _BASELINE_DIR not in sys.path:
    sys.path.insert(0, _BASELINE_DIR)
