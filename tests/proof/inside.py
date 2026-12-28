"""The new engine's commands run inside a worker process, so that each call does not start Python.

What the launcher starts (boot.py) is run for every command, and the engine's modules are dropped
before and after, so a call meets them as fresh as a new process would. Only the standard library
stays loaded.
"""

import contextlib
import importlib.machinery
import io
import os
import runpy
import sys

from plain import words_of
from requests import DIST, PARTS, REQUESTS, New, a_second_person

ENGINE_MODULES = tuple(p.stem for p in (DIST / "engine").glob("*.py"))


_compiled = {}
_compile = importlib.machinery.SourceFileLoader.source_to_code


def _once(loader, data, path, **options):
    """A module's source is compiled once in a worker; it is still run anew on every call."""
    if (path, data) not in _compiled:
        _compiled[path, data] = _compile(loader, data, path, **options)
    return _compiled[path, data]


def _forget():
    for name in ENGINE_MODULES:
        sys.modules.pop(name, None)


class Inside(New):
    def command(self, *args, stdin="", me=True) -> str:
        env, was_in, was_at = dict(os.environ), sys.stdin, os.getcwd()
        path, argv = list(sys.path), list(sys.argv)
        os.environ.pop("ORCH_ID", None)
        if me and getattr(self, "run", ""):
            os.environ["ORCH_ID"] = self.run
        out = io.StringIO()
        sys.stdin = io.TextIOWrapper(io.BytesIO(stdin.encode("utf-8")), encoding="utf-8")
        sys.argv = [str(self.engine), *args]
        _forget()
        try:
            os.chdir(self.repo.path)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    runpy.run_path(str(self.engine), run_name="__main__")
                except SystemExit as stop:
                    if isinstance(stop.code, str):
                        print(stop.code)
        finally:
            os.chdir(was_at)
            sys.stdin, sys.argv, sys.path[:] = was_in, argv, path
            os.environ.clear()
            os.environ.update(env)
            _forget()
        return out.getvalue()


def play_job(side, request, part, crew) -> dict:
    """{'item | moment': {decision, words}} of one part of a request's life; closes the side."""
    try:
        if crew:
            a_second_person(side)
        out = {}
        for life in part:
            for item, moment, output in life(side, request):
                out[f"{item} | {moment}"] = words_of(output, side)
        return out
    finally:
        side.close()


def new_job(job) -> dict:
    importlib.machinery.SourceFileLoader.source_to_code = _once
    request, part, crew = job
    return play_job(Inside(), REQUESTS[request], PARTS[part], crew)
