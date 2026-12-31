"""A green record counts only readers sent for that unit, on that code, who read all of it."""

import unittest

from harness import FOLDER, Case, Repo, Transcript, posix

READ_ALL = "PARTS : orders: read\nNOT READ : none\nVERDICT : PASS"
THREE = ("backend-reviewer", "business-validator", "business-validator")


class Record(Case):
    def setup_run(self, units=False):
        repo = Repo(self.base, "rr", {"a/x.py": "a\n", "b/x.py": "b\n",
                                      f"{FOLDER}/project.md": "Base branch: main\n"})
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("a/x.py", "a2\n")
        repo.write("b/x.py", "b2\n")
        repo.commit("work")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        if units:
            ledger = f"{FOLDER}/work/x/reviews/ledger.md"
            repo.write(ledger, repo.read(ledger) + "Unit: a = a/*\nUnit: b = b/*\n")
        self.said = Transcript(self.base / "t.jsonl")
        self.number = 0
        return repo, run

    def send(self, repo, area, kinds=THREE, report=READ_ALL, sid="s", how="handback"):
        sent = []
        for kind in kinds:
            self.number += 1
            ident = f"aaaaaaaa{self.number:04d}"
            self.said.reader(repo, ident, kind, area, sid=sid)
            if how == "handback":
                self.said.handback(ident, report)
                self.said.notified(ident, "This agent's report was delivered to you as a message.")
            elif how == "notified":
                self.said.notified(ident, report)
            sent.append(ident)
        return sent

    def seen(self, repo, sid="s"):
        """The guard sees the step before the command runs, as it does for every call."""
        repo.hook("Bash", sid, {"command": "echo"}, transcript_path=posix(self.said.path))

    def record(self, repo, *extra, unit="", sid="s", readers="backend security P1 P2"):
        self.seen(repo, sid)
        unit = ("--unit", unit) if unit else ()
        return repo.orch("rounds", "record", "x", "--clean", "--readers", readers, "--not-read", "none",
                         *unit, *extra, sid=sid)

    def refused(self, label, got, part="no complete reading"):
        self.ok(got[0] != 0 and part in got[1], label, got[1])

    def taken(self, label, got):
        self.ok(got[0] == 0, label, got[1])

    def test_only_a_complete_report_counts(self):
        repo, _ = self.setup_run()
        self.refused("nobody was sent", self.record(repo))
        self.send(repo, "x", how="silent")
        self.refused("still running", self.record(repo))
        for ident in self.send(repo, "x", how="silent"):
            self.said.use("TaskStop", {"task_id": ident})
        self.refused("stopped", self.record(repo))
        for ident in self.send(repo, "x", how="silent"):
            self.said.notified(ident, READ_ALL, status="failed")
        self.refused("failed", self.record(repo))
        for ident in self.send(repo, "x", how="silent"):
            self.said.notified(ident)
        self.refused("no report", self.record(repo))
        for report in ("NOT READ : none of the server files were opened", "NOT READ : none, except the server",
                       "NOT READ : Nothing in the phone app was read", "VERDICT : PASS"):
            self.send(repo, "x", report=report)
            self.refused(report, self.record(repo))
        self.send(repo, "x", report="NOT READ : None.\nNOT SEEN : no pictures here")
        self.taken("read all, something nobody could see", self.record(repo))
        self.finish()

    def test_a_report_in_the_notification_counts(self):
        repo, _ = self.setup_run()
        self.send(repo, "x", how="notified")
        self.taken("notified", self.record(repo))
        self.finish()

    def test_readers_are_tied_to_their_unit_and_a_fault_keeps_the_others(self):
        repo, _ = self.setup_run(units=True)
        self.send(repo, "x/a")
        self.send(repo, "x/b")
        self.send(repo, "other/a")
        self.seen(repo)
        repo.orch("rounds", "record", "x", "--unit", "a", "--faults", "1", sid="s")
        self.refused("its readers are spent by the fault", self.record(repo, unit="a"))
        self.taken("the other unit keeps its readings", self.record(repo, unit="b"))
        self.send(repo, "x/a")
        self.taken("fresh readers", self.record(repo, unit="a"))
        self.refused("the crossing wants readers of its own", self.record(repo, unit="crossing"), "ux-reviewer")
        self.send(repo, "x/crossing", kinds=(*THREE, "ux-reviewer"))
        self.taken("crossing", self.record(repo, unit="crossing"))
        self.finish()

    def test_readers_are_spent_once_and_stale_after_a_code_change(self):
        repo, _ = self.setup_run()
        self.send(repo, "x")
        self.taken("first", self.record(repo))
        self.refused("the same readers again", self.record(repo))
        self.send(repo, "x")
        repo.write("a/x.py", "a3\n")
        repo.commit("changed after they were sent")
        self.refused("they read other code", self.record(repo))
        self.finish()

    def test_every_partial_reader_of_the_unit_blocks(self):
        repo, _ = self.setup_run()
        self.send(repo, "x")
        self.send(repo, "x", kinds=("security-auditor",), report="NOT READ : webhooks")
        self.refused("security left something unread", self.record(repo), "security-auditor")
        self.send(repo, "x", kinds=("security-auditor",))
        self.taken("read by a later one", self.record(repo))
        self.finish()

    def test_carried_angles_spellings_and_repairs(self):
        repo, _ = self.setup_run()
        self.send(repo, "x")
        self.taken("first", self.record(repo))
        self.send(repo, "x", kinds=("business-validator",))
        self.refused("a carried security angle is no code reader",
                     self.record(repo, "--carried", "security P2", readers="backend P1"), "code reader")
        got = repo.orch("rounds", "record", "x", "--clea", "--readers", "backend security P1 P2",
                        "--not-read", "none", "--milestone", "", sid="s")
        self.refused("an abbreviated spelling", got)
        repo.replace(f"{FOLDER}/work/x/reviews/ledger.md", "Kind: feature", "Kind: repair - x")
        self.refused("a repair has readers too", self.record(repo))
        self.finish()

    def test_the_runs_earlier_readers_count_and_outside_a_run_nothing_is_checked(self):
        repo, run = self.setup_run()
        self.send(repo, "x")
        repo.says("bind", "today", run, me=run)
        self.said = Transcript(self.base / "today.jsonl")
        self.taken("sent by the run's earlier session", self.record(repo, sid="today"))
        got = repo.orch("rounds", "record", "x", "--clean", "--readers", "backend security P1 P2",
                        "--not-read", "none")
        self.taken("a person in a terminal", got)
        self.finish()

    def test_the_users_word_frees_a_record_after_a_refused_merge(self):
        repo, run = self.setup_run()
        repo.hook("Bash", "s", {"command": "gh pr create --fill"}, transcript_path=posix(self.said.path))
        self.refused("no readers", self.record(repo))
        self.said.add({"type": "user", "message": {"content": "record it without the readers please"}})
        repo.says("allow", "wave", "record it without the readers please", me=run)
        self.taken("freed", self.record(repo))
        self.finish()


if __name__ == "__main__":
    unittest.main()
