"""A study passes only on a test set looked at once; other projects hear nothing of it."""

import json
import unittest

from harness import FOLDER, Case, Repo, Transcript, posix, sent

F = f"{FOLDER}/work/f"
STUDY = """milestone : M01
planner   : experiment-designer
question  : switch the reminder?
measure   : auc, higher
bar       : gain 0.05
baseline  : today's rule
seeds     : 3
train_ids : ids/train
val_ids   : none
test_ids  : ids/test
sealed    : data/sealed
train     : python train.py
score     : python score.py data/sealed
budget    : 2 runs; 1 h; 0
"""
RESULT = ("study", "result", "f", "s1", "met", "--value", "0.80", "--baseline-value", "0.70",
          "--seeds", "3", "--judge", "methods-reviewer")


class Studies(Case):
    def project(self, domains="software, machine-learning"):
        repo = Repo(self.base, "st", {f"{FOLDER}/project.md": "Base branch: main\n",
                                      f"{F}/feature.md": f"# f\ndomains: {domains}\n",
                                      f"{F}/milestones/f-M01.md": "- [ ] M01-T01 a\n",
                                      f"{F}/studies/s1.md": STUDY, "ids/train": "a\nb\n", "ids/test": "c\nd\n"})
        run = repo.init("st")
        repo.says("bind", "sid", run, me=run)
        tx = Transcript(repo.path / ".git" / "t.jsonl")

        def sh(command):
            return repo.hook("Bash", "sid", {"command": command}, transcript_path=posix(tx.path))

        def close():
            return repo.hook("Edit", "sid", {"file_path": f"{repo.here}/{F}/milestones/f-M01.md",
                                             "old_string": "- [ ]", "new_string": "state: done\n- [x]"},
                             transcript_path=posix(tx.path))

        return repo, run, tx, sh, close

    def test_register_refuses_overlap_and_a_spent_set(self):
        repo, _, _, sh, _ = self.project()
        repo.write("ids/test", "a\nc\n")
        self.has("shared items", repo.says("study", "register", "f", "s1"), "may not overlap")
        repo.write("ids/test", "c\nd\n")
        self.has("registered", repo.says("study", "register", "f", "s1"), "registered s1")
        sh("python score.py data/sealed")
        repo.write(f"{F}/studies/s2.md", STUDY)
        self.has("spent items", repo.says("study", "register", "f", "s2"), "already scored")
        self.finish()

    def test_one_look_numbers_and_the_judge_pass_it(self):
        repo, _, tx, sh, close = self.project()
        self.has("no study yet holds the close", close(), "no settled study")
        repo.says("study", "register", "f", "s1")
        self.hasnt("one scoring", sh("python score.py data/sealed"), "deny")
        self.has("not two", sh("python score.py data/sealed"), "already scored")
        self.has("nor a peek", sh("head data/sealed/rows.csv"), "sealed test data")
        self.has("nor from a program", sh("python -c \"open('data/sealed/x')\""), "sealed test data")
        self.hasnt("ordinary work is free", sh("git commit -m 'split data' && cat ids/train"), "deny")
        command = "orch " + " ".join(RESULT)
        self.has("the judge must have reported", sh(command), "has not reported")
        tx.use("Agent", sent("methods-reviewer", "read"), "report", {"agentId": "abcdef12"})
        self.hasnt("then it may be recorded", sh(command), "deny")
        self.has("numbers under the bar", repo.says(*[a if a != "0.80" else "0.72" for a in RESULT]), "do not meet")
        self.has("the planner never passes", repo.says(*RESULT[:-1], "experiment-designer"), "never its planner")
        self.has("met", repo.says(*RESULT), "s1: met")
        self.hasnt("and the milestone closes", close(), "deny")
        self.finish()

    def test_a_second_scoring_on_the_users_word_spends_the_study(self):
        repo, run, tx, sh, close = self.project()
        repo.says("study", "register", "f", "s1")
        sh("python score.py data/sealed")
        repo.says("allow", "study", "yes score it again", me=run)
        tx.add({"type": "user", "message": {"content": "yes score it again"}})
        self.hasnt("let through", sh("python score.py data/sealed"), "deny")
        self.has("and never passes", repo.says(*RESULT), "more than once")
        self.has("nor closes", close(), "no result that counts")
        self.finish()

    def test_a_crash_is_reopened_on_the_users_word_only(self):
        repo, run, tx, sh, _ = self.project()
        repo.says("study", "register", "f", "s1")
        sh("python score.py data/sealed")
        self.has("asks the user", sh("orch study reopen f s1"), "user's call")
        repo.says("allow", "study", "it crashed, run again", me=run)
        tx.add({"type": "user", "message": {"content": "it crashed, run again"}})
        self.hasnt("with their word", sh("orch study reopen f s1"), "deny")
        repo.says("study", "reopen", "f", "s1")
        self.hasnt("scored again", sh("python score.py data/sealed"), "deny")
        self.has("and passes", repo.says(*RESULT), "s1: met")
        self.finish()

    def test_runs_edits_records_and_a_negative_answer(self):
        repo, _, _, sh, close = self.project()
        repo.says("study", "register", "f", "s1")
        for _ in range(2):
            self.hasnt("within budget", sh("python train.py --seed 1"), "deny")
        self.has("past it", sh("python train.py"), "used its 2 runs")
        self.has("records are the engine's", sh(f"rm -r {F}/studies/records/"), "deny")
        repo.replace(f"{F}/studies/s1.md", "gain 0.05", "gain 0.001")
        self.has("a moved bar voids it", repo.says(*RESULT), "void")
        repo.replace(f"{F}/studies/s1.md", "gain 0.001", "gain 0.05")
        repo.says("study", "result", "f", "s1", "not-met")
        self.hasnt("not met closes the work", close(), "deny")
        self.finish()

    def test_a_milestone_may_need_none_and_other_work_is_untouched(self):
        repo, _, _, _, close = self.project()
        repo.replace(f"{F}/milestones/f-M01.md", "- [ ]", "STUDY M01: N/A, data plumbing only\n- [ ]")
        self.hasnt("with its reason", close(), "deny")
        repo.replace(f"{F}/milestones/f-M01.md", "STUDY M01: N/A, data plumbing only\n", "")
        repo.replace(f"{F}/feature.md", "software, machine-learning", "software")
        self.hasnt("software alone owes none", close(), "deny")
        self.finish()


if __name__ == "__main__":
    unittest.main()
