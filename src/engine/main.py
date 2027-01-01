"""The engine's command line: every command and hook."""

from __future__ import annotations

import argparse

import allowing
import channel
import claims
import codestate
import domains
import guard
import hooklimit
import identity
import indexes
import lessons
import lifecycle
import locks
import project
import reading
import renewing
import rounds
import skills
import starthooks
import stop
import study
import summary
from repo import home, root
from say import utf8


def cmd_rounds(args) -> None:
    """The review ledger; its index follows what was recorded."""
    rounds.cmd_rounds(args)
    top = home()
    if top:
        indexes.write(top, args.feature)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="orch", description="cross-session orchestrator coordination")
    sub = p.add_subparsers(dest="cmd", required=True)

    def command(name, fn, help=None, **defaults):
        sp = sub.add_parser(name, **({"help": help} if help else {}))
        sp.set_defaults(fn=fn, **defaults)
        return sp

    command("install", starthooks.cmd_install, "make this package's launcher callable from every worktree")
    command("renew-pins", renewing.cmd_renew, "for a person: renew each open run's copy from this package")
    command("init", lifecycle.cmd_init, "mint an ORCH id and create state").add_argument("slug", nargs="?")

    sp = command("register", lifecycle.cmd_register, "declare branch, worktree, task, files")
    sp.add_argument("--orch")
    for flag in ("branch", "worktree", "task", "status", "base", "notes", "files"):
        sp.add_argument(f"--{flag}")

    sp = command("heartbeat", lifecycle.cmd_heartbeat, "process-lifetime liveness signal")
    sp.add_argument("action", choices=["start", "stop", "beat"])
    sp.add_argument("orch", nargs="?")
    command("_beat", lifecycle.cmd__beat).add_argument("orch")

    command("skills", skills.cmd_skills, "the skills of this project: id, what for, path").add_argument("--agent")

    sp = command("lesson", lessons.cmd_lesson, "what a fault taught: new, check, for")
    sp.add_argument("action", choices=["new", "check", "for"])
    sp.add_argument("what", nargs="*", help="new: what goes wrong; for: paths")
    sp.add_argument("--applies", nargs="+")
    sp.add_argument("--from", dest="origin")
    sp.add_argument("--reading", default="", help="for: the feature a reader reads, whose lessons are left out")
    sp.add_argument("--private", action="store_true")
    sp.add_argument("--separate", action="store_true")

    command("role", domains.cmd_role, "one domain role, for the runner that takes it on").add_argument("name")
    command("roster", domains.cmd_roster, "the roles of domains and when to send them").add_argument(
        "domains", nargs="+")

    command("domains", domains.cmd_domains, "the domains of work and when a task needs each")
    sp = command("study", study.cmd_study, "a study: register, result, reopen, show")
    sp.add_argument("action", choices=["register", "result", "reopen", "show"])
    sp.add_argument("feature")
    sp.add_argument("id")
    sp.add_argument("verdict", nargs="?", help="result: met, not-met or inconclusive")
    for flag in ("value", "baseline-value", "seeds", "judge"):
        sp.add_argument(f"--{flag}")
    sp.add_argument("--scored-outside", action="store_true", help="result: scored by the user, on their word")

    command("who", lifecycle.cmd_who,"every session, liveness, unread counts")
    command("status", lifecycle.cmd_status, "who + queue + contracts + decisions + open questions")

    sp = command("send", channel.cmd_send, "post to the shared channel")
    for name in ("to", "type", "subject"):
        sp.add_argument(name)
    sp = command("inbox", channel.cmd_inbox, "what is new for you", _mark=False)
    sp.add_argument("orch", nargs="?")
    sp.add_argument("--all", action="store_true")
    command("drain", channel.cmd_drain, "what is new, and mark it read", all=False,
            _mark=True).add_argument("orch", nargs="?")
    command("chat", channel.cmd_chat, "conversation view (paginated)").add_argument(
        "count", nargs="?", default=str(channel.CHAT_DEFAULT))
    command("search", channel.cmd_search, "find a message across live + archived history").add_argument("pattern")
    command("open", channel.cmd_open, "questions still awaiting a reply")
    sp = command("ack", channel.cmd_ack, "answer and retire an ASK/CLAIM/CONFLICT")
    sp.add_argument("msgid")
    sp.add_argument("note", nargs="?")
    command("monitor-cmd", channel.cmd_monitor_cmd, "print the tail command for Monitor").add_argument(
        "orch", nargs="?")
    command("fmt", channel.cmd_fmt).add_argument("--me", default="")

    command("guard", guard.cmd_guard, "PreToolUse hook: the gates, and a remark on contended files")
    command("stopcheck", stop.cmd_stopcheck, "Stop hook: keep going while milestone tasks are unticked")
    command("session-start", starthooks.cmd_session_start, "SessionStart hook: startup and resume")
    command("after-reset", starthooks.cmd_after_reset, "SessionStart hook: after a compaction")

    sp = command("context", reading.cmd_context, "what is read after a context reset, and its size")
    sp.add_argument("run", nargs="?")
    sp.add_argument("--orch")
    command("index", reading.cmd_index, "make the lists of open briefs, decisions and reviews").add_argument("--orch")

    sp = command("rounds", cmd_rounds, "review wave of a feature: init, record, reset, show")
    sp.add_argument("action", choices=["init", "record", "reset", "show"])
    sp.add_argument("feature")
    sp.add_argument("note", nargs="?", help="reset: what was found outside a wave")
    sp.add_argument("--branch", help="init: the feature branch")
    sp.add_argument("--orch")
    sp.add_argument("--readers", help="record: who read, with the business readers' organizations")
    sp.add_argument("--carried", help="record: angles and readers not read again, still green")
    sp.add_argument("--clean", action="store_true", help="record: the wave found nothing (green)")
    sp.add_argument("--faults", type=int)
    sp.add_argument("--milestone", help="record: an earlier wave of a milestone; it does not count")
    sp.add_argument("--unit", help="record, reset: the unit read, or crossing")

    sp = command("allow", allowing.cmd_allow, "record the user's word or an emergency: one refused call passes")
    sp.add_argument("kind")
    sp.add_argument("reason")
    sp.add_argument("--orch")
    command("state", summary.cmd_state, "the run in ten lines").add_argument("--orch")

    sp = command("bind", lifecycle.cmd_bind, "bind an ORCH id to a SESSION id (Stop hook identity)")
    sp.add_argument("session", help="the hook payload's session_id")
    sp.add_argument("orch", nargs="?", help="defaults to this cwd's orchestrator")

    sp = command("lock", locks.cmd_lock, "cross-session mutex")
    sp.add_argument("action", choices=["acquire", "release", "steal", "status"])
    sp.add_argument("name", nargs="?", default="MIGLOCK")
    sp.add_argument("note", nargs="?")

    sp = command("claim", claims.cmd_claim, "claim a shared surface that is NOT a file")
    sp.add_argument("kind")
    sp.add_argument("value")
    sp.add_argument("note", nargs="?")
    command("contracts", claims.cmd_contracts)
    sp = command("decide", claims.cmd_decide, "record a binding ruling and broadcast it")
    sp.add_argument("scope")
    sp.add_argument("text")
    command("decisions", claims.cmd_decisions)
    command("promote", claims.cmd_promote, "drop a ruling once the repo's docs own it").add_argument("n", type=int)
    command("overlap", claims.cmd_overlap, "declared-file collision check (pre-dispatch)").add_argument(
        "orch", nargs="?")
    sp = command("mergeq", claims.cmd_mergeq, "integration order across sessions")
    sp.add_argument("action", choices=["add", "done", "list"])
    sp.add_argument("surface", nargs="?", default="general")

    command("gc", channel.cmd_gc, "retire finished messages, release landed claims").add_argument(
        "base", nargs="?")
    sp = command("reap", lifecycle.cmd_reap, "classify and garbage-collect dead sessions")
    sp.add_argument("base", nargs="?")
    sp.add_argument("--apply", action="store_true")
    sp = command("sweep", lifecycle.cmd_sweep, "end-of-session cleanup")
    sp.add_argument("orch", nargs="?")
    sp.add_argument("base", nargs="?")
    return p


def main(argv: list[str] | None = None) -> None:
    utf8()
    project.base_ref.cache_clear()
    codestate.code_changes.cache_clear()
    args = parser().parse_args(argv)
    if args.cmd in identity.CWD_DERIVED_CMDS:
        identity.check_identity_guard(root(), args.cmd, args)
    # Running out of time ends the process, so only a command line is timed, never a caller in this one.
    with hooklimit.limited(args.cmd if argv is None else ""):
        args.fn(args)


if __name__ == "__main__":
    main()
