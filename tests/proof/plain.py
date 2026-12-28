"""A hook's words with what names one temporary project taken out (as tests/refusals/play.py does)."""

import importlib.util
import sys
from pathlib import Path

_FOLDER = Path(__file__).resolve().parents[1] / "refusals"
sys.path.insert(0, str(_FOLDER))
_spec = importlib.util.spec_from_file_location("refusals_play", _FOLDER / "play.py")
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)

plain = _module.plain
