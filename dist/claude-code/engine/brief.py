"""The user reads why something is decided before it is built: the brief check and its card."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from agentrules import needs_brief
from agents import LOOKUP_AGENTS, bare
from allowing import log, take_allow
from domains import refusal as role_refusal
from layout import norm
from names import FOLDER
from pointers import doc
from repo import root
from sessions import sid_file

BRIEF_TITLE = re.compile(r"^[\s>*_#`]*BUSINESS BRIEF\s+BB-\d+.*$", re.M)
BRIEF_KEPT = re.compile(r"^(?:#+\s*|BUSINESS BRIEF\s+)BB-\d+.*$", re.M)


def _briefs_in(text: str, title: re.Pattern) -> list[str]:
    """Every brief in a text: what stands between <brief> and </brief>.

    Without tags, as in a kept brief, it runs from its title to the next empty line.
    """
    text = text.replace("\r\n", "\n")
    tagged = re.findall(r"<brief>\s*(.*?)\s*</brief>", text, re.S | re.I)
    if tagged:
        return [re.sub(r"\n\s*\n+", "\n", b) for b in tagged if title.search(b)]
    return [text[m.start():].lstrip().split("\n\n", 1)[0].rstrip()
            for m in title.finditer(text)]


def _brief_for_reading(brief: str) -> str:
    """The card the user reads: what, for whom, one example, why, and the way back.

    Only the lines named here are printed, so nothing else of an agent's prompt comes along.
    """
    lines = [re.sub(r"^[\s>*_#`]+", "", line).rstrip() for line in brief.split("\n")]
    fields: dict[str, str] = {}
    label = ""
    for line in lines[1:]:
        m = re.match(r"^([A-Z][A-Z0-9 &?]*?)\s*:\s+(.*)$", line)
        if m:
            label = m.group(1)
            fields[label] = m.group(2)
        elif label:
            fields[label] += f" {line.strip()}"
    title = re.sub(r"^BUSINESS BRIEF\s+", "", lines[0].strip())
    head, _, rest = title.partition(" ")
    out = [f"DECISION {head}  {re.sub('^[—–:-]+ *', '', rest)}"]
    why = fields.get("BECAUSE") or fields.get("DECISION", "")
    if "BECAUSE" in why:
        why = why.split("BECAUSE", 1)[1].strip()
    for name, text in (("For", fields.get("WHO & WHEN")),
                       ("Example", fields.get("EXAMPLE 1") or fields.get("EXAMPLE")),
                       ("Why", why),
                       ("If it goes wrong", fields.get("GOES WRONG"))):
        if text:
            out.append(f"  {name}: {text}")
    return "\n".join(out)


def _is_kept(path: str) -> bool:
    p = norm(path)
    kept = "/" + FOLDER.lower() + "/work/briefs/" in p and p.endswith(".md")
    return kept or p.rsplit("/", 1)[-1] == "briefs.md" and "/private/index/" not in p


def brief_check(payload: dict) -> tuple[str | None, str | None, str | None]:
    """(why this act must wait, a reminder for the model, what to show the user).

    A short card of the brief is shown once per session, from where a decision always passes: an
    agent's prompt, an answer to an agent, a kept brief. Only a brief without its example or its
    reason is refused, and a builder that carries none while mending nothing. It binds only a
    session that runs a run, and any error lets the call through.
    """
    nothing = (None, None, None)
    try:
        r = root()
        sid = str(payload.get("session_id") or "").strip()
        if not sid or payload.get("agent_id") or not sid_file(r, sid).exists():
            return nothing
        tool = payload.get("tool_name")
        call = payload.get("tool_input") or {}
        if tool in ("Agent", "Task"):
            if bare(call.get("subagent_type")) in LOOKUP_AGENTS:
                return nothing
            text = str(call.get("prompt") or "")
            why = role_refusal(call)
            if why and not take_allow(r, "brief", str(payload.get("transcript_path") or "")):
                log(r, "", "brief", "refused", why)
                return f"{why} Read {doc('06-team/roster.md')}", None, None
            if needs_brief(call) and not take_allow(r, "brief", str(payload.get("transcript_path") or "")):
                log(r, "", "brief", "refused", "builder without a brief")
                return (
                    f"This builder has no business brief, names no decision (SERVES: or NO DECISION:) and "
                    f"mends nothing. Read {doc('01-protocol/sop-4-delegation-template.md')}"), None, None
            briefs = _briefs_in(text, BRIEF_TITLE)
        elif tool == "SendMessage":
            briefs = _briefs_in(str(call.get("message") or ""), BRIEF_TITLE)
        elif tool in ("Edit", "Write") and _is_kept(str(call.get("file_path") or "")):
            old = Path(str(call["file_path"]))
            before = old.read_text(encoding="utf-8") if old.exists() else ""
            before = before.replace("\r\n", "\n")
            after = (str(call.get("content") or "") if tool == "Write" else before.replace(
                str(call.get("old_string") or "").replace("\r\n", "\n"),
                str(call.get("new_string") or "").replace("\r\n", "\n"),
                -1 if call.get("replace_all") else 1))
            known = _briefs_in(before, BRIEF_KEPT)
            briefs = [b for b in _briefs_in(after, BRIEF_KEPT) if b not in known]
        else:
            return nothing
        thin = [b.split("\n", 1)[0] for b in briefs
                if "example" not in b.lower() or "because" not in b.lower()]
        if thin:
            return (
                f"This brief has no example or no BECAUSE: {'; '.join(thin)}. "
                f"Read {doc('01-protocol/sop-10-business-brief.md')}"), None, None
        seen = r / "read" / f".briefs-{re.sub(r'[^A-Za-z0-9_-]', '', sid)}"
        done = seen.read_text(encoding="utf-8").split() if seen.exists() else []
        show = []
        for b in briefs:
            mark = hashlib.sha256(" ".join(b.split()).lstrip("# ").encode("utf-8")).hexdigest()[:16]
            if mark not in done:
                done.append(mark)
                show.append(_brief_for_reading(b))
        if not show:
            return nothing
        seen.write_text("\n".join(done), encoding="utf-8")
        return None, None, "\n\n".join(show)
    except Exception:
        return nothing
