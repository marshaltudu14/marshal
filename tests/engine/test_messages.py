"""Sessions, messages, locks, claims, overlap, clean-up and reaping (sections 1 to 18 of the old suite)."""

import json
import threading
import unittest

from harness import Case, Repo


class Sessions(Case):
    def test_sessions_messages_locks_and_reaping(self):
        repo = Repo(self.base, "repo")
        repo.write(".git/info/exclude", ".marshal/\n")
        repo.git("branch", "feat/live")
        repo.git("branch", "feat/landed")
        orch, says = repo.orch, repo.says
        R = repo.coord

        # 1 empty state
        chat = says("chat").lower()
        self.ok("empty" in chat or "nothing" in chat, "chat on empty channel", chat)
        self.has("open on empty channel", says("open"), "nothing outstanding")
        self.has("search with no matches", says("search", "zzz"), "no message matches")
        self.has("who with no sessions", says("who"), "none")
        self.has("gc on empty state", says("gc"), "nothing to retire")
        self.ok(orch("reap")[0] == 0, "reap with no sessions")

        # 2 identity
        A, B = repo.init("alpha"), repo.init("beta")
        self.ok(A.startswith("ORCH-alpha-"), "init returns an id", A)
        again = repo.init("alpha")
        self.ok(again.startswith("ORCH-alpha-"), "init is idempotent per slug and minute", again)
        code, out = orch("register", "--orch", "NOPE-999", "--branch", "x")
        self.ok(code != 0, "register rejects unknown session")
        self.has("register error is explanatory", out, "unknown session")

        # 3 messaging
        says("register", "--orch", A, "--branch", "feat/live", "--files", "src/a/**")
        says("register", "--orch", B, "--branch", "feat/landed", "--files", "src/a/shared.ts")
        says("heartbeat", "beat", me=A)
        says("heartbeat", "beat", me=B)
        says("send", B, "ASK", "question-1", me=A, stdin="body line one\nbody line two\n")
        inbox = says("inbox", me=B)
        self.has("recipient sees the ASK", inbox, "question-1")
        self.has("multi-line body preserved", inbox, "body line two")
        self.hasnt("sender does not see own message", says("inbox", me=A), "question-1")
        self.ok(orch("send", B, "BOGUS", "x", me=A)[0] != 0, "invalid type rejected")
        code, out = orch("send", "ORCH-ghost-x", "FYI", "to-ghost", me=A, stdin="x\n")
        self.ok(code == 0, "send to unknown session still posts", out)
        self.has("warns about unknown recipient", out, "warning")

        # 4 special characters
        says("send", B, "FYI", "special-chars", me=A,
             stdin='quotes " and \\ backslash and {json:"like"} and emoji ok \u2713\n')
        out = says("inbox", "--all", me=B)
        self.has("special chars survive JSON round-trip", out, "backslash")
        self.has("json-looking body survives", out, "json")

        # 5 ack
        msg = says("open", me=A).split()[0]
        self.ok(orch("ack", "ZZZ-nope", me=B)[0] != 0, "ack of unknown id rejected")
        self.ok(orch("ack", msg, "answered", me=B)[0] == 0, "ack of real id succeeds")
        self.has("acked question no longer outstanding", says("open", me=A), "nothing outstanding")
        self.has("asker receives the ACK", says("inbox", me=A), "ACK")

        # 6 shared visibility
        C = repo.init("gamma", me=B)
        says("heartbeat", "beat", me=C)
        says("send", B, "CONFLICT", "a-to-b-only", me=A, stdin="private-ish\n")
        self.has("third session sees message addressed to another", says("inbox", me=C), "a-to-b-only")

        # 7 locks
        self.ok(orch("lock", "acquire", "MIGLOCK", "w1", me=A)[0] == 0, "acquire free lock")
        self.ok(orch("lock", "acquire", "MIGLOCK", "w1", me=A)[0] == 0, "re-acquire by holder is a no-op success")
        self.ok(orch("lock", "acquire", "MIGLOCK", "w1", me=B)[0] != 0, "second session is refused")
        self.has("queue is visible", says("lock", "status", "MIGLOCK", me=B), "queued")
        self.ok(orch("lock", "release", "MIGLOCK", me=B)[0] != 0, "non-holder cannot release")
        self.ok(orch("lock", "steal", "MIGLOCK", me=B)[0] != 0, "cannot steal from a LIVE holder")
        self.ok(orch("lock", "release", "MIGLOCK", me=A)[0] == 0, "holder releases")
        self.has("lock reads free after release", says("lock", "status", "MIGLOCK", me=A), "free")

        # 8 contracts
        self.ok(orch("claim", "route", "//area", "mine", me=A)[0] == 0, "first claim succeeds")
        self.ok(orch("claim", "route", "//area", "mine again", me=A)[0] == 0, "re-claiming is not contested")
        code, out = orch("claim", "route", "//area", "theirs", me=B)
        self.ok(code != 0, "different session contests", out)
        self.has("contest names the holder", out, A)

        # 9 overlap
        code, out = orch("overlap", me=A)
        self.ok(code != 0, "overlap detected exits non-zero", out)
        self.has("overlap names the peer", out, B)
        D = repo.init("delta", me=B)
        says("register", "--orch", D, "--files", "totally/unrelated/**")
        code, out = orch("overlap", me=D)
        self.ok(code == 0, "no overlap exits zero", out)
        self.has("reminds about non-file collisions", out, "contracts")

        # 10 corrupt and torn files
        with open(R / "channel.jsonl", "a", encoding="utf-8") as fh:
            fh.write('{"broken json\n')
        self.ok(orch("open", me=A)[0] == 0, "torn channel line does not crash open")
        self.ok(orch("inbox", me=A)[0] == 0, "torn channel line does not crash inbox")
        (R / "sessions" / "CORRUPT.json").write_text("not json at all\n", encoding="utf-8")
        self.ok(orch("who", me=A)[0] == 0, "corrupt session file does not crash who")
        (R / "sessions" / "CORRUPT.json").unlink()

        # 11 gc and archive
        for one in (A, B, C, D):
            says("drain", me=one)
        code, out = orch("gc", "main", me=A)
        self.ok(code == 0, "gc runs", out)
        self.has("gc reports channel action", out, "channel:")
        self.has("unanswered CONFLICT survives gc", says("open", me=A), "a-to-b-only")
        self.has("archive still readable after gc", says("chat", "all", me=A), "question-1")
        self.has("search finds archived message", says("search", "question-1", me=A), "question-1")

        # 12 read position survives compaction
        says("drain", me=C)
        says("send", "ALL", "FYI", "post-gc", me=A, stdin="after-compaction\n")
        out = says("inbox", me=C)
        self.has("new message seen after gc", out, "post-gc")
        self.hasnt("old read messages not re-delivered", out, "question-1")

        # 13 reap states
        for branch, name in (("feat/live", "l.txt"), ("feat/landed", "m.txt")):
            repo.git("checkout", "-q", branch)
            repo.write(name, "x\n")
            repo.commit(name)
        repo.git("checkout", "-q", "main")
        repo.git("merge", "-q", "--no-ff", "feat/landed", "-m", "merge")
        says("heartbeat", "beat", me=A)
        says("heartbeat", "beat", me=B)
        (R / "heartbeat" / f"{C}.json").write_text(json.dumps({"epoch": 1, "iso": "old", "pid": 0}),
                                                   encoding="utf-8")
        says("register", "--orch", C, "--branch", "feat/live")
        out = says("reap", "main")
        for state in ("LIVE", "LEAKED", "ORPHANED"):
            self.has(f"{state} classified", out, state)
        says("reap", "main", "--apply")
        self.ok((R / "sessions" / f"{C}.json").is_file(), "ORPHANED session not deleted")

        # 14 legacy sessions
        (R / "heartbeat" / f"{D}.json").unlink(missing_ok=True)
        self.has("no-heartbeat session is LEGACY", says("reap", "main"), "LEGACY")
        says("reap", "main", "--apply")
        self.ok((R / "sessions" / f"{D}.json").is_file(), "LEGACY session not reaped")

        # 15 sweep guards
        code, out = orch("sweep", A, "main", me=A)
        self.ok(code != 0, "sweep refuses while branch unmerged", out)
        self.has("refusal explains why", out, "unmerged")
        code, out = orch("sweep", B, "main", me=B)
        self.ok(code == 0, "sweep succeeds when work landed", out)
        self.ok(not (R / "sessions" / f"{B}.json").exists(), "swept session file removed")

        # 16 concurrent writers (the channel's own append, from several threads)
        from store import append_line
        threads = [threading.Thread(target=append_line, args=(R / "channel.jsonl", {
            "id": f"M{i}", "epoch": i, "iso": "x", "type": "FYI", "frm": A, "to": "ALL",
            "re": f"conc-{i}", "body": "concurrent " * 50})) for i in range(1, 9)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        bad = 0
        for line in (R / "channel.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                json.loads(line) if line.strip() else None
            except ValueError:
                bad += 1
        self.ok(bad <= 1, "only the deliberately torn line is invalid", bad)
        self.has("all concurrent messages landed", says("search", "conc-8", me=A), "conc-8")

        # 17 sweep warns about unanswered questions
        E = repo.init("eps", me=B)
        says("heartbeat", "beat", me=E)
        says("register", "--orch", E, "--branch", "feat/landed")
        says("send", E, "ASK", "owed", me=A, stdin="answer me\n")
        self.has("sweep warns about unanswered mail", says("sweep", E, "main", me=E), "unanswered")

        # 18 another repository sees nothing of this one
        other = Repo(self.base, "other")
        other.init("zeta")
        self.hasnt("other repo cannot see repo1 traffic", other.says("inbox"), "conc-8")
        self.hasnt("other repo cannot see repo1 sessions", other.says("who"), "alpha")
        self.finish()


if __name__ == "__main__":
    unittest.main()
