"""Commands that harm no record are free; removing a record of a feature that owes work is refused."""

import json
import unittest

from harness import FOLDER, Case, Repo, posix

FEATURE = f"{FOLDER}/work/g/feature.md"
MILESTONE = f"{FOLDER}/work/g/milestones/g-M01.md"


class Records(Case):
    def project(self):
        repo = Repo(self.base, "fr", {f"{FOLDER}/project.md": "Base branch: main\n",
                                      FEATURE: "# g\n", MILESTONE: "- [ ] M01-T01 a\n",
                                      "src/a.py": "a\n"})
        run = repo.init("fr")
        repo.says("bind", "sid", run, me=run)
        return repo, run

    def refused(self, repo, command, tool="Bash"):
        return '"deny"' in repo.hook(tool, "sid", {"command": command})

    def test_harmless_commands_are_free(self):
        repo, _ = self.project()
        here, log = repo.here, posix(self.base / "o.log")
        for command in (
            f"cd {here} && git add -A && git commit -m x; S=/tmp/s; bash $S/x.sh > $S/x.log",
            f"cd {here} && bash $S/x.sh > $S/x.log",
            f"cd {here} && cat {FEATURE} > $OUT/copy.log",
            f"cd {here} && cat {FEATURE} > $OUT",
            f"cd {here} && ls {FOLDER}/work/g/ 2>$null",
            "for f in a b; do echo x > /tmp/$f.log; done; cat " + FEATURE,
            "python - <<'E'\np='a/b'.split('/')\nopen('/tmp/o.txt','w').write('\\n'.join(p))\nE",
            f"cd {here} && python - <<'E'\ns=open('{FEATURE}').read()\nopen('{log}','w').write(s)\nE",
            f"python -c \"import os; os.remove('{log}'); print(open('{FEATURE}').read().split('/'))\"",
            f"cd {here} && python - <<'E'\nimport shutil, tempfile\nd = tempfile.mkdtemp()\n"
            "shutil.rmtree(d)\nprint('a'.replace('\\\\', '/'))\nE",
            f"cd {here} && git commit -m 'unlink the old rows' && python -c \"print('{FOLDER}/')\"",
            f"cat > /tmp/t.py <<'EOF'\nrm {FEATURE}\nsrc/a.py\nEOF",
            f"S=/tmp/s; cat > $S/t.py <<'EOF'\nprint('src/a.py')\nEOF",
            f"echo x > $SCRATCH/t.txt; cat src/a.py",
            f"rm -rf /tmp/other/{FOLDER}/private/runs/ORCH-x/pinned",
        ):
            self.ok(not self.refused(repo, command), f"free: {command}",
                    repo.hook("Bash", "sid", {"command": command}))
        self.finish()

    def test_removing_files_elsewhere_under_an_unknown_folder_is_free(self):
        repo, _ = self.project()
        common = "$(git rev-parse --git-common-dir)"
        for command in (
            f"G={common}; rm -rf ${{G}}/orchestration/{{orch.py,gates.py,__pycache__}} .claude/orchestration && git add -A .",
            f"G={common}; rm -rf \"$G\"/orchestration/__pycache__ .claude/orchestration; ls .",
            f"rm -rf \"{common}\"/orchestration/orch.py .claude/orchestration && git add -A .",
            f"rm -rf \"{common}/orchestration/orch.py\" && git add -A .",
            f"rm -rf {common}/orchestration/{{orch.py,gates.py,__pycache__}} && git add .",
            f"cd {repo.here} && git rm -r -q .claude/orchestration && rm -rf {common}/orchestration/__pycache__ && git add .",
        ):
            self.ok(not self.refused(repo, command), f"free: {command}",
                    repo.hook("Bash", "sid", {"command": command}))
        self.finish()

    def test_a_record_behind_braces_or_a_substitution_stays_refused(self):
        repo, _ = self.project()
        folder, top = f"{FOLDER}/work/g", "$(git rev-parse --show-toplevel)"
        for command in (
            f"rm -rf {folder}/{{feature.md,pages.md}}",
            f"rm {FOLDER}/work/{{g,h}}/feature.md",
            f"rm ${{ROOT}}/{FEATURE}",
            f"rm \"{top}\"/{FEATURE}",
            f"rm -rf {top}/{folder}",
            f"x=$(rm {FEATURE})/y",
            f"{{ rm {FEATURE}; }}",
        ):
            self.ok(self.refused(repo, command), f"refused: {command}")
        self.finish()

    def test_a_record_of_owed_work_stays_refused(self):
        repo, run = self.project()
        here, folder = repo.here, f"{FOLDER}/work/g"
        for command in (
            f"rm {FEATURE}",
            f"cd {here} && rm -rf {folder}",
            f"d={folder}; rm $d/feature.md",
            f"d={here}/{folder}; echo x > $d/feature.md",
            f"rm $ROOT/{FEATURE}",
            f"echo x > $ROOT/{FEATURE}",
            f"for f in {folder}/*.md; do rm \"$f\"; done",
            f"F={FEATURE}; S=/tmp; echo > $F",
            f"rm $(echo {FEATURE})",
            f"python -c \"import os; os.remove('{FEATURE}')\"",
            f"python - <<'E'\nimport os\nd = '{folder}'\nos.remove(os.path.join(d, 'feature.md'))\nE",
            f"python - <<'E'\nimport shutil\nshutil.rmtree('{folder}')\nE",
            f"python - <<'E'\nfrom pathlib import Path\nPath('{FEATURE}').unlink()\nE",
            f"python - <<'E'\np = '{FEATURE}'\nopen(p, 'w').write('')\nE",
            f"python - <<'E'\nimport glob, os\nfor f in glob.glob('{folder}/*.md'):\n    os.remove(f)\nE",
            f"python - {FEATURE} <<'E'\nimport os, sys\nos.remove(sys.argv[1])\nE",
            f"node -e \"require('fs').rmSync('{folder}', {{recursive: true}})\"",
        ):
            self.ok(self.refused(repo, command), f"refused: {command}")
        self.ok(self.refused(repo, f"Remove-Item {FEATURE}", "PowerShell"), "PowerShell")
        pinned = f"{FOLDER}/private/runs/{run}/pinned"
        self.ok(self.refused(repo, f"rm -rf {pinned}"), "the run's own copy")
        self.ok(self.refused(repo, f"P={pinned}; rm -rf $P"), "through a variable")
        self.finish()


if __name__ == "__main__":
    unittest.main()
