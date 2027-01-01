"""What a typed command does to the studies of a run: a scoring, a run, a look into the sealed set."""

from __future__ import annotations

import re

import study
from facts import Facts
from layout import norm
from pointers import doc
from programtargets import LITERAL, code_of
from shelltargets import _PROGRAM, _WORD, _segments

STEP = "05-stages/study.md"
_OWN = re.compile(r"(?:\borch\b|\blaunch[\"']?|\bmain\.py[\"']?)\s+(allow|study)\b\s*(\w*)(.*)", re.S)
_PREFIX = re.compile(r"^\s*(?:(?:do|then|else|sudo|command|env|time|nohup|(?:uv|poetry|pipenv)\s+run)\s+|\w+=\S*\s+)*")


def _active(facts: Facts) -> list:
    return [(f, s) for f in facts.features() for s in study.registered(f)]


def _runs(segment: str, command: str) -> bool:
    want = " ".join(command.split())
    return bool(want) and (segment == want or segment.startswith(want + " "))


def _names(text: str, masked: str, whole: str, sealed: str) -> bool:
    """A word of the segment, or a text of the program it runs, points at the sealed path."""
    words = [w.strip("\"'").split("=")[-1] for w in _WORD.findall(text)]
    if _PROGRAM.search(masked):
        piped = whole[:whole.find(text)].rstrip().endswith("|")
        words += LITERAL.findall(code_of(text, whole, piped))
    for word in words:
        path = norm(word).removeprefix("./")
        if path == sealed or path.startswith(sealed + "/") or path.endswith("/" + sealed) or f"/{sealed}/" in path:
            return True
    return False


def _walk(command: str, facts: Facts):
    """(acts to record, why the command is refused) for every study of the run."""
    active = _active(facts)
    if not active:
        return [], ""
    acts, more = [], {}
    for text, masked in _segments(command):
        segment = " ".join(_PREFIX.sub("", text).split())
        if _OWN.search(segment):
            continue
        for feature, seen in active:
            fields, ident = seen["register"]["fields"], seen["id"]
            key = (str(feature), ident)
            looks, runs = more.get(key, (0, 0))
            if _runs(segment, fields["score"]):
                if seen["looks"] + looks >= 1:
                    return acts, (f"The sealed set of study {ident} was already scored, and a second scoring spends "
                                  f"it. A scoring that crashed with no number is reopened on the user's word.")
                acts.append((feature, ident, "look"))
                more[key] = (looks + 1, runs)
            elif _runs(segment, fields.get("train", "")):
                cap = int(re.match(r"\d*", fields["budget"]).group() or 0)
                if seen["runs"] + runs >= cap:
                    return acts, f"Study {ident} has used its {cap} runs."
                acts.append((feature, ident, "run"))
                more[key] = (looks, runs + 1)
            elif _names(text, masked, command, norm(fields["sealed"]).strip("/").removeprefix("./")):
                return acts, f"This names the sealed test data of study {ident}. Only its score command reads it."
    return acts, ""


def refusal(command: str, facts: Facts, session: dict) -> str:
    own = _OWN.search(command)
    if own and own.group(1) == "study":
        action, rest = own.group(2), own.group(3)
        why = ""
        if action == "reopen":
            why = "Reopening a scoring is the user's call."
        elif action == "result" and "--scored-outside" in rest:
            why = "That the sealed set was scored outside this session is the user's word."
        elif action == "result" and re.search(r"(?<![\w-])met\b", rest):
            judge = re.search(r"--judge[= ]+([\w-]+)", rest)
            if judge and not any(a["type"] == judge.group(1) and a["done"] for a in session["agents"].values()):
                why = f"{judge.group(1)} has not reported in this session, so nobody has passed this study."
        if why:
            return f"{why} Read {doc(STEP)}"
    why = _walk(command, facts)[1]
    return f"{why} Read {doc(STEP)}" if why else ""


def record(command: str, facts: Facts) -> None:
    """The command goes ahead: every scoring and run in it counts, a second one by the user's word too."""
    for feature, seen in _active(facts):
        fields = seen["register"]["fields"]
        for text, _ in _segments(command):
            segment = " ".join(_PREFIX.sub("", text).split())
            if _runs(segment, fields["score"]):
                study.add(feature, seen["id"], "look")
            elif _runs(segment, fields.get("train", "")):
                study.add(feature, seen["id"], "run")
