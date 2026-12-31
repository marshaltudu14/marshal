"""What the merge and push check reads: plain commands, what reaches the base, and only this repository."""

import unittest

from harness import FOLDER, Case, Repo, posix


class Landing(Case):
    def setup_run(self, name="ln", remote_name="origin"):
        repo = Repo(self.base, name, {"app.py": "a\n", "other.py": "o\n",
                                      f"{FOLDER}/project.md": "Base branch: develop\nRelease branches: main\n"})
        repo.git("checkout", "-q", "-b", "develop")
        remote = self.base / f"{name}.git"
        repo.git("init", "-q", "--bare", str(remote))
        repo.git("remote", "add", remote_name, str(remote))
        repo.git("push", "-q", remote_name, "main", "develop")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        return repo, run

    def feature(self, repo, run, branch="feat/x", file="app.py", text="b\n", review=True):
        repo.git("checkout", "-q", "-b", branch, "develop")
        repo.write(file, text)
        repo.commit("work")
        if review:
            name = branch.split("/")[-1]
            repo.says("rounds", "init", name, "--branch", branch, me=run)
            repo.orch("rounds", "record", name, "--clean", "--readers", "backend security P1 P2",
                      "--not-read", "none")
        repo.git("checkout", "-q", "develop")

    def said(self, repo, command):
        return repo.hook("Bash", "s", {"command": command})

    def refused(self, repo, command):
        self.has(command, self.said(repo, command), '"deny"')

    def passes(self, repo, command):
        self.hasnt(command, self.said(repo, command), '"deny"')

    def test_a_reviewed_branch_may_be_squashed_picked_or_deleted(self):
        for how in ("merge and delete", "squash and delete", "pick"):
            repo, run = self.setup_run(how.replace(" ", ""))
            self.feature(repo, run)
            if how == "merge and delete":
                repo.git("merge", "-q", "--no-ff", "-m", "m", "feat/x")
            elif how == "squash and delete":
                repo.git("merge", "-q", "--squash", "feat/x")
                repo.git("commit", "-qm", "squashed")
            else:
                repo.git("cherry-pick", "feat/x")
            repo.git("branch", "-q", "-D", "feat/x")
            self.hasnt(how, self.said(repo, "git push origin develop"), '"deny"')
        self.finish()

    def test_code_added_in_a_merge_commit_is_not_read(self):
        repo, run = self.setup_run()
        self.feature(repo, run)
        repo.git("merge", "-q", "--no-ff", "--no-commit", "feat/x")
        repo.write("other.py", "slipped in\n")
        repo.commit("merge")
        self.refused(repo, "git push origin develop")
        self.finish()

    def test_a_direct_change_that_restores_old_content_is_not_read(self):
        repo, run = self.setup_run()
        self.feature(repo, run)
        repo.git("merge", "-q", "--no-ff", "-m", "m", "feat/x")
        repo.git("push", "-q", "origin", "develop")
        repo.write("app.py", "a\n")
        repo.commit("undone on the base")
        self.refused(repo, "git push origin develop")
        self.finish()

    def test_plain_spellings_of_the_same_step(self):
        repo, run = self.setup_run()
        self.feature(repo, run, review=False)
        repo.git("checkout", "-q", "feat/x")
        repo.git("checkout", "-q", "develop")
        for command in ("git merge -", "git merge feat/x # done", "gh pr merge feat/x",
                        "gh api -X PUT repos/{owner}/{repo}/pulls/12/merge",
                        "gh api --method PUT repos/{owner}/{repo}/pulls/12/merge"):
            self.refused(repo, command)
        repo.write("app.py", "direct\n")
        repo.commit("straight onto the base")
        for command in ("git push origin :", "git push origin 'refs/heads/*:refs/heads/*'"):
            self.refused(repo, command)
        self.passes(repo, "ls # never gh pr merge feat/x")
        self.finish()

    def test_a_base_known_only_at_the_remote(self):
        repo, run = self.setup_run()
        self.feature(repo, run, review=False)
        repo.git("checkout", "-q", "feat/x")
        repo.git("branch", "-q", "-D", "develop")
        for command in ("git switch develop && git merge feat/x", "git checkout develop && git merge feat/x"):
            self.refused(repo, command)
        self.finish()

    def test_a_remote_by_another_name(self):
        repo, run = self.setup_run(remote_name="up")
        repo.write("app.py", "direct\n")
        repo.commit("straight onto the base")
        self.refused(repo, "git push up develop")
        self.finish()

    def test_another_repository_is_left_alone(self):
        repo, _ = self.setup_run()
        other = Repo(self.base, "other")
        other.git("checkout", "-q", "-b", "topic")
        other.write("z.py", "1\n")
        other.commit("work")
        other.git("checkout", "-q", "main")
        for command in (f"git -C {other.here} merge topic", f"cd {other.here} && git merge topic",
                        f"cd {other.here} && gh pr create --head topic"):
            self.passes(repo, command)
        self.ok(not other.coord.exists(), "nothing is made there")
        self.finish()


if __name__ == "__main__":
    unittest.main()
