"""A reviewer is told to read how a review is run, and writes its report whole."""

import unittest

from harness import FOLDER, ROOT, Case, Repo


class Reports(Case):
    def test_every_reader_reads_the_review_instruction_first(self):
        readers = 0
        for source in (ROOT / "src" / "agents").rglob("*.md"):
            if "role: reader" not in source.read_text(encoding="utf-8").split("\n---", 1)[0]:
                continue
            readers += 1
            built = (ROOT / "dist" / "claude-code" / "agents" / source.name).read_text(encoding="utf-8")
            first = built.split("\n---", 1)[1].strip().split("\n\n", 1)[0]
            self.has(source.name, first, "core/05-stages/review-rounds.md` and follow it")
        self.ok(readers > 3, "the readers were found", str(readers))
        self.finish()

    def test_a_long_report_and_finding_are_written_whole(self):
        repo = Repo(self.base, "rp", {"app.py": "a\n"})
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        for name in (f"{FOLDER}/work/x/reviews/2026-01-01-report.md", f"{FOLDER}/private/findings/x/f.md",
                     f"{FOLDER}/private/runs/{run}/agents/r.md"):
            said = repo.hook("Write", "s", {"file_path": str(repo.path / name), "content": "x\n" * 20000})
            self.hasnt(name, said, '"deny"')
            self.hasnt(name, said, "over its limit")
        self.finish()


if __name__ == "__main__":
    unittest.main()
