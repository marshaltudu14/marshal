"""A hook's words with what names one temporary project taken out (as tests/refusals/play.py does)."""

import importlib.util
import re
import sys
from pathlib import Path

_FOLDER = Path(__file__).resolve().parents[1] / "refusals"
sys.path.insert(0, str(_FOLDER))
from made_up import said  # noqa: E402

_spec = importlib.util.spec_from_file_location("refusals_play", _FOLDER / "play.py")
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)

plain = _module.plain


def words_of(output: str, side) -> dict:
    """A hook's decision and words; a command's printed refusal counts as a decision."""
    result = said(output)
    if not result["words"] and output.lstrip().startswith(("ERROR", "error:", "orch:", "MARSHAL:")):
        result = {"decision": "refused", "words": output.strip()}
    elif not result["words"] and "a green wave names" in output:
        result = {"decision": "refused", "words": output.strip()}
    words = plain(result["words"], side)
    words = words.replace("\\", "/")
    words = re.sub(r"\.(claude/workflows/orchestrate|marshal/private/runs/<run>/pinned/core)/", "core/", words)
    words = re.sub(r"ran-\d+|\d{4}-\d\d-\d\dT[\d:]+Z?", "<time>", words)
    result["words"] = words
    return result
