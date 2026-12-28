"""What hook lessons refuse, and the rules said at the first edit of a path they cover.

Matching is plain: a lesson file never runs anything.
"""

import re
from pathlib import Path

from edits import written
from facts import Facts
from indexes import fitted
from lesson_files import Lesson, load, matches, one_line
from names import COMMAND, FOLDER
from package import limits
from shellwords import mask
from shelltargets import _segments

_READS = {"cat", "head", "tail", "less", "more", "type", "grep", "egrep", "rg", "ag", "findstr", "find",
          "ls", "dir", "echo", "printf", "get-content", "gc", "get-childitem", "gci", "select-string",
          "sls", "write-host", "write-output"}
_PREFIX = re.compile(r"^\s*(?:(?:do|then|else|sudo|command|env|time)\s+|\w+=\S*\s+)*")
_GIT_READS = re.compile(r"git(?:\.exe)?(?:\s+-[Cc]\s+\S+)*\s+(?:log|diff|show|grep|blame|status)\b", re.I)
_OWN = re.compile(rf"(?:\borch\b|\b{re.escape(COMMAND)}\b|\blaunch[\"']?|\bmain\.py[\"']?)\s+(?:allow|lesson)\b")
_SEPARATORS = re.compile(r"[;&|\n(){}]")
_MENDING = re.compile(rf"(?:^|/){re.escape(FOLDER)}/(?:work|private)/lessons/", re.I)


def _exempt(text: str) -> bool:
    """Reading, the user's word and the engine's own lesson commands are never refused."""
    words = _PREFIX.sub("", text).split()
    verb = words[0].strip("\"'").replace("\\", "/").split("/")[-1].lower() if words else ""
    return verb in _READS or bool(_GIT_READS.match(" ".join(words))) or bool(_OWN.search(text))


def command_hit(pattern: str, command: str) -> bool:
    """The text stands in a part of the command that does something; quoted words are only named."""
    want = " ".join(pattern.split())
    plain = not re.search(r"[\"']", pattern)
    if _SEPARATORS.search(pattern):  # it spans commands, so the whole is held against it
        return not _exempt(command) and want in " ".join((mask(command) if plain else command).split())
    return any(want in " ".join((masked if plain else text).split())
               for text, masked in _segments(command) if not _exempt(text))


def write_hit(where: str, part: str, path: str, before: str, after: str) -> bool:
    """The write brings the text into a file the pattern covers."""
    return matches([where], path) and after.count(part) > before.count(part)


def _hits(rule: tuple, example: str) -> bool:
    """Does a rule refuse an example: a command, or `path :: text` for a write?"""
    where, part = rule
    path, sep, content = example.partition(" :: ")
    if where is None:
        return not sep and command_hit(part, example)
    return bool(sep) and write_hit(where, part, path.strip(), "", content)


def refuses(lesson: Lesson, example: str) -> bool:
    return any(_hits(rule, example) for rule in lesson.rules)


def failed_examples(lesson: Lesson) -> list[str]:
    """Why the rules of a hook lesson are not applied; empty when they are sound."""
    if not lesson.rules:
        return ["a hook lesson needs a 'refuse-command:' or 'refuse-write: <paths> :: <text>' line"]
    found = [f"it needs a '{key}:' example" for key, there in
             (("refused", lesson.refused), ("passes", lesson.passes)) if not there]
    found += [f"the example '{e}' is not refused" for e in lesson.refused if not refuses(lesson, e)]
    found += [f"the passing example '{e}' is refused" for e in lesson.passes if refuses(lesson, e)]
    found += [f"no 'refused:' example shows the rule '{part}'" for where, part in lesson.rules
              if lesson.refused and not any(_hits((where, part), e) for e in lesson.refused)]
    return found


def _refusal(lesson: Lesson) -> str:
    return (f"{lesson.title}. {lesson.rule} (lesson {lesson.name}). If this one call is right, ask the user "
            f"and record it: orch allow lesson \"<what the user said>\".")


def lesson_rule(tool: str, call: dict, command: str, agent: str, facts: Facts, said: dict) -> tuple[str, list]:
    """(refusal, remarks) of the project's lessons for this call."""
    if not command and tool not in ("Edit", "Write"):
        return "", []
    lessons, broken = load(facts.home)
    notes = [(f"lesson:{p.name}", "unread", f"The lesson {p.name} cannot be read, so it is not applied: "
                                            f"mend it, then run orch lesson check.") for p in broken]
    hooks = []
    for lesson in lessons:
        if lesson.held != "hook":
            continue
        wrong = failed_examples(lesson)
        if wrong:
            notes.append((f"lesson:{lesson.name}", wrong[0], f"The lesson {lesson.name} is not applied: "
                                                             f"{wrong[0]}. Mend it."))
        else:
            hooks.append(lesson)

    if command:
        for lesson in hooks:
            if any(where is None and command_hit(part, command) for where, part in lesson.rules):
                return _refusal(lesson), notes
        return "", notes

    path = str(call.get("file_path") or "")
    if not path or not facts.in_trees(path):
        return "", notes
    path = facts.relative(path)
    if _MENDING.search(path):
        return "", notes
    before = facts.text(Path(call["file_path"]))
    after = written(tool, call, before).replace("\r\n", "\n")
    for lesson in hooks:
        if any(where and write_hit(where, part, path, before, after) for where, part in lesson.rules):
            return _refusal(lesson), notes

    key = f"lessons-said:{agent}"
    given = said.get(key, [])
    due = [l for l in lessons if l.held != "guard" and l.name not in given and matches(l.applies, path)]
    if due:
        text = fitted([one_line(l) for l in due], limits()["lessonsPerPrompt"], f"{FOLDER}/work/lessons/")
        said[key] = given + [l.name for l in due]
        notes.insert(0, (f"lessons:{agent}", ",".join(said[key]), f"Lessons for {path}:\n{text}"))
    return "", notes
