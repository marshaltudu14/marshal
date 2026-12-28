"""Did the user say this? Read from the session's own record, where only they write as themselves."""

from __future__ import annotations

import json
import re

WHOLE_ONLY_UNDER = 8  # a shorter phrase counts only when it is the whole message
_NOT_THEIRS = re.compile(r"<(system-reminder|task-notification|local-command-stdout|agent-message|"
                         r"teammate-message)\b.*?(?:</\1>|\Z)", re.S)
_COMMAND = re.compile(r"<command-args>(.*?)</command-args>", re.S)


def _plain(text: str) -> str:
    return " ".join(text.split()).lower()


def _typed(record: dict, asked: set) -> list[str]:
    """What the user wrote or answered in one record."""
    if record.get("isSidechain") or record.get("isMeta") or record.get("isCompactSummary"):
        return []
    attached = record.get("attachment") or {}
    if attached.get("type") == "queued_command":
        return [str(attached.get("prompt") or "")]
    content = (record.get("message") or {}).get("content")
    if record.get("type") == "assistant":
        asked.update(b.get("id") for b in content or []
                     if isinstance(b, dict) and b.get("name") == "AskUserQuestion")
        return []
    if record.get("type") != "user":
        return []
    if isinstance(content, str):
        return [content]
    out = []
    for block in content or []:
        if block.get("type") == "text":
            out.append(str(block.get("text") or ""))
        elif block.get("type") == "tool_result" and block.get("tool_use_id") in asked:
            result = record.get("toolUseResult")
            answers = result.get("answers") if isinstance(result, dict) else None
            out += [str(a) for a in (answers or {}).values()]
    return out


def said(transcript: str, words: str) -> bool:
    """Are `words` (a leading 'user:' aside) the user's own in this session?"""
    wanted = _plain(re.sub(r"^\s*(user|emergency)\s*:", "", words, flags=re.I))
    if not wanted or not transcript:
        return False
    asked: set = set()
    try:
        with open(transcript, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    texts = _typed(json.loads(line), asked)
                except (ValueError, AttributeError):
                    continue
                for text in texts:
                    command = _COMMAND.search(text)
                    text = _plain(command.group(1) if command else _NOT_THEIRS.sub(" ", text))
                    if wanted == text or len(wanted) >= WHOLE_ONLY_UNDER and wanted in text:
                        return True
    except OSError:
        return False
    return False
