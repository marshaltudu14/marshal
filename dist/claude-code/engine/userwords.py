"""Did the user say this? Read from the session's own record, where only they write as themselves."""

from __future__ import annotations

import json
import os
import re

WHOLE_ONLY_UNDER = 8  # a shorter phrase counts only when it is the whole message
CHUNK = 4 * 1024 * 1024  # read at a time, from the end
_NOT_THEIRS = re.compile(r"<(system-reminder|task-notification|local-command-stdout|"
                         r"teammate-message)\b.*?(?:</\1>|\Z)"
                         # a report may quote its closing tag, so only one that starts a line ends it
                         r"|<agent-message\b.*?(?:\n</agent-message>|\Z)", re.S)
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


def _blocks_back(path: str):
    """A file from its end, in blocks of whole lines: what was said last is usually what is looked for."""
    with open(path, "rb") as fh:
        end, tail = fh.seek(0, os.SEEK_END), []
        while end:
            start = max(0, end - CHUNK)
            fh.seek(start)
            piece = fh.read(end - start)
            end = start
            cut = piece.find(b"\n") + 1
            if start and not cut:
                tail.append(piece)  # inside one long line
                continue
            keep = cut if start else 0
            yield b"".join([piece[keep:], *reversed(tail)])
            tail = [piece[:keep]]


def said(transcript: str, phrases: list[str]) -> int | None:
    """Which of `phrases` (a leading 'user:' aside) are the user's own words in this session; None for none.

    A session record grows to gigabytes, so it is read once for all phrases, from its end, and only a line
    that holds every plain word of a phrase is parsed.
    """
    wanted = [_plain(re.sub(r"^\s*(user|emergency)\s*:", "", p, flags=re.I)) for p in phrases]
    marks = {i: [m.encode() for m in re.findall(r"[a-z0-9]+", w)] for i, w in enumerate(wanted) if w}
    if not marks or not transcript:
        return None

    def among(texts: list[str]) -> int | None:
        for text in texts:
            command = _COMMAND.search(text)
            text = _plain(command.group(1) if command else _NOT_THEIRS.sub(" ", text))
            for i in marks:
                if wanted[i] == text or len(wanted[i]) >= WHOLE_ONLY_UNDER and wanted[i] in text:
                    return i
        return None

    answered: dict = {}  # an answer counts once the call it answers proves to be a question to the user
    try:
        for block in _blocks_back(transcript):
            low = block.lower()
            live = [m for m in marks.values() if all(w in low for w in m)]
            if not live and not answered:
                continue
            for line, folded in zip(reversed(block.split(b"\n")), reversed(low.split(b"\n"))):
                held = any(all(w in folded for w in m) for m in live)
                if not held and not (answered and b"AskUserQuestion" in line):
                    continue
                try:
                    record = json.loads(line.decode("utf-8", "replace"))
                    asked: set = set()
                    found = among(_typed(record, asked))
                    if found is not None:
                        return found
                    for ident in asked & answered.keys():
                        return answered[ident]
                    content = (record.get("message") or {}).get("content")
                    for part in content if isinstance(content, list) else []:
                        if held and part.get("type") == "tool_result":
                            found = among(_typed(record, {part.get("tool_use_id")}))
                            if found is not None:
                                answered[part.get("tool_use_id")] = found
                except (ValueError, AttributeError):
                    continue
    except OSError:
        return None
    return None
