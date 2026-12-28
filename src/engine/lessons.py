"""`orch lesson new | check | for`."""

import re

from indexes import fitted
from layout import private, show, work
from lesson_files import load, matches, one_line
from lesson_rule import failed_examples, refuses
from names import FOLDER
from package import limits
from repo import git, home
from say import die

HELD = ("guard", "hook", "text")


def _faults(lesson, top, files: list[str]) -> list[str]:
    """What is wrong with one lesson."""
    out = []
    if not lesson.title:
        out.append("no '# <what goes wrong>' line")
    if lesson.held not in HELD:
        out.append("'held:' is guard <path of the check>, hook or text")
    if lesson.held == "guard" and not (lesson.guard and (top / lesson.guard).is_file()):
        out.append(f"the guard {lesson.guard or '(none named)'} is not there")
    if not lesson.applies:
        out.append("no 'applies:' path patterns")
    elif not any(matches(lesson.applies, f) for f in files):
        out.append(f"'applies:' matches no file: {', '.join(lesson.applies)}. Correct it or delete the lesson")
    out += [f"no '{key}:' line" for key, value in (("from", lesson.origin), ("until", lesson.until))
            if not value]
    if not lesson.rule or lesson.rule.startswith("<"):
        out.append("no rule written under the head")
    if lesson.held == "text" and not lesson.no_check:
        out.append("a text lesson says why no check can be made: 'no-check: <why>'")
    if lesson.held == "hook":
        out += failed_examples(lesson)
    most = limits()["files"]["lesson"]
    if lesson.size > most:
        out.append(f"{lesson.size} bytes, the limit is {most}")
    return out


def check(top) -> tuple[list[str], list[str]]:
    """(what is wrong, what the lead may want to merge)."""
    lessons, broken = load(top)
    listed = git("-C", str(top), "ls-files", "--cached", "--others", "--exclude-standard") or ""
    files = listed.splitlines()
    wrong = [f"{p.name}: cannot be read" for p in broken]
    for lesson in lessons:
        wrong += [f"{lesson.name}: {fault}" for fault in _faults(lesson, top, files)]
    for one in lessons:
        for other in lessons:
            if one is not other and one.held == other.held == "hook":
                wrong += [f"{one.name} refuses what {other.name} says passes: {e}"
                          for e in other.passes if refuses(one, e)]
    texts = sum(1 for l in lessons if l.held == "text")
    if texts > limits()["openTextLessons"]:
        wrong.append(f"{texts} open text lessons, at most {limits()['openTextLessons']}: merge some, make "
                     f"checks of them, or retire them")
    paths = {}
    for lesson in lessons:
        if lesson.applies:
            paths.setdefault(tuple(sorted(lesson.applies)), []).append(lesson.name)
    notes = [f"on the same paths, merge them if the fault is one: {', '.join(names)}"
             for names in paths.values() if len(names) > 1]
    return wrong, notes


def _covering(top, paths: list[str], reading: str = "") -> list:
    """Unguarded lessons on these paths, without those of the feature being read."""
    return [l for l in load(top)[0] if l.held != "guard" and not (reading and l.origin == reading)
            and any(matches(l.applies, p) for p in paths)]


def _new(top, args) -> None:
    fault = " ".join(args.what).strip()
    slug = re.sub(r"[^a-z0-9]+", "-", fault.lower()).strip("-")[:60].rstrip("-")
    if not slug:
        die("say what goes wrong: orch lesson new \"<fault>\" --applies <paths>")
    wanted = args.applies or []
    near = [l for l in load(top)[0]
            if any(matches(l.applies, p) for p in wanted) or any(matches(wanted, p) for p in l.applies)]
    for lesson in near:
        print(one_line(lesson))
    if near and not args.separate:
        print("These cover the same paths. The same fault: rewrite that file. Another fault: repeat with "
              "--separate.")
        raise SystemExit(1)
    path = (private(top) if args.private else work(top)) / "lessons" / f"{slug}.md"
    if path.exists():
        die(f"{show(path, top)} exists already: rewrite it")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((f"# {fault}\nheld: <guard <path of the check> | hook | text>\n"
                      f"applies: {', '.join(wanted) or '<path patterns>'}\nfrom: {args.origin or '<feature>'}\n"
                      f"until: <the reason it exists>\n\n<the rule, one or two sentences>\n").encode("utf-8"))
    print(show(path, top))


def cmd_lesson(args) -> None:
    top = home()
    if not top:
        die("not inside a checkout")
    if args.action == "new":
        _new(top, args)
    elif args.action == "for":
        lines = [one_line(l) for l in _covering(top, args.what, args.reading)]
        print(fitted(lines, limits()["lessonsPerPrompt"], f"{FOLDER}/work/lessons/"), end="")
    else:
        wrong, notes = check(top)
        print("\n".join(wrong + notes) or "the lessons are sound")
        if wrong:
            raise SystemExit(1)
