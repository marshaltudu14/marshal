"""Skills: what `orch skills` lists, whose skill wins, which agents count, and what stays untouched."""

import json
import unittest

from harness import FOLDER, ROOT, Case, Repo, posix

import agents
import runs


def skill(name, description="Use it.", agents_=None, kinds=None):
    meta = ([f"  agents: {agents_}"] if agents_ else []) + ([f'  kinds: "{kinds}"'] if kinds else [])
    return "\n".join(["---", f"name: {name}", f"description: {description}", "license: MIT",
                      *(["metadata:", *meta] if meta else []), "---", "", f"# {name}", ""])


class Skills(Case):
    def project(self, files=None):
        return Repo(self.base, "sk", files or {f"{FOLDER}/project.md": "Base branch: main\n"})

    def test_ours_are_listed_for_the_agent_that_uses_them(self):
        repo = self.project()
        out = repo.says("skills", "--agent", "backend-implementer")
        self.has("one of ours", out, "find-the-cause")
        self.has("with its path", out, posix(ROOT / "src" / "library" / "find-the-cause" / "SKILL.md"))
        self.has("and what it is for", out, "Debug by proof")
        self.hasnt("not another agent's", out, "check-screen-access")
        self.has("the package's prefix is no other agent",
                 repo.says("skills", "--agent", "marshal:backend-implementer"), "find-the-cause")
        self.has("without an agent all are listed", repo.says("skills"), "check-screen-access")
        self.finish()

    def test_the_project_wins(self):
        repo = self.project()
        repo.write(".claude/skills/find-the-cause/SKILL.md", skill("find-the-cause", "Theirs."))
        out = repo.says("skills", "--agent", "backend-implementer")
        self.has("the tool folder of the project hides ours", out, ".claude/skills/find-the-cause")
        self.hasnt("ours is gone", out, "src/library/find-the-cause")
        repo.write(".agents/skills/reset-the-test-data/SKILL.md", skill("reset-the-test-data"))
        self.has("a skill that names no agent is for every agent",
                 repo.says("skills", "--agent", "frontend-builder"), "reset-the-test-data")
        repo.write(f"{FOLDER}/skills/find-the-cause/SKILL.md", skill("find-the-cause", "Grown here."))
        out = repo.says("skills", "--agent", "backend-implementer")
        self.has("what the workflow grew beats the tool folder", out, "Grown here.")
        self.hasnt("which is hidden", out, "Theirs.")
        repo.write("docs/debug.md", skill("find-the-cause", "Named in the facts."))
        repo.write(f"{FOLDER}/project.md", "skill find-the-cause: docs/debug.md\n")
        out = repo.says("skills", "--agent", "backend-implementer")
        self.has("a line of the project facts beats all", out, "Named in the facts.")
        self.hasnt("and hides the rest", out, "Grown here.")
        repo.write(f"{FOLDER}/project.md", "- skill find-the-cause: none\n")
        self.hasnt("none means none", repo.says("skills", "--agent", "backend-implementer"), "find-the-cause")
        repo.write(f"{FOLDER}/project.md", "skill find-the-cause: docs/gone.md\n")
        out = repo.says("skills", "--agent", "backend-implementer")
        self.has("a named file that is not there is said", out, "docs/gone.md, which is not there")
        self.hasnt("and ours does not take its place", out, "Debug by proof")
        self.finish()

    def test_only_the_skills_of_the_projects_kinds(self):
        repo = self.project({f"{FOLDER}/project.md": "kinds: []\n"})
        repo.write(f"{FOLDER}/skills/pages/SKILL.md", skill("pages", kinds="web-app"))
        repo.write(f"{FOLDER}/skills/always/SKILL.md", skill("always", kinds="*"))
        out = repo.says("skills")
        self.has("for every kind", out, "always")
        self.hasnt("not for a kind the project does not have", out, "pages |")
        repo.write(f"{FOLDER}/project.md", "kinds: web-app\n")
        self.has("its own kind", repo.says("skills"), "pages |")
        repo.write(f"{FOLDER}/project.md", "Base branch: main\n")
        self.has("nothing said yet hides nothing", repo.says("skills"), "pages |")
        self.finish()

    def test_a_folded_description_and_a_long_list(self):
        repo = self.project()
        repo.write(".claude/skills/folded/SKILL.md",
                   "---\nname: folded\ndescription: >-\n  First part\n  second part.\n---\n")
        self.has("folded lines are joined", repo.says("skills"), "First part second part.")
        for n in range(60):
            repo.write(f"{FOLDER}/skills/s{n:02}/SKILL.md", skill(f"s{n:02}", "d" * 200))
        out = repo.says("skills")
        self.ok(len(out.encode("utf-8")) <= 4100, "the list is bounded", len(out))
        self.has("what does not fit is counted", out, "more open in")
        self.finish()

    def test_an_oversized_skill_is_refused(self):
        repo = self.project()
        G1 = repo.init("sk")
        repo.write(f"{FOLDER}/private/runs/{G1}/board.md", "# BOARD\nNOW: building\n")
        repo.says("bind", "sk-sid", G1, me=G1)
        path = f"{repo.here}/{FOLDER}/skills/reset-data/SKILL.md"
        out = repo.hook("Write", "sk-sid", {"file_path": path, "content": "x" * 20000})
        self.has("far over 8 KB is not written", out, '"deny"')
        self.has("with the limit", out, "8192")
        self.finish()

    def test_an_update_leaves_the_projects_skills_and_lessons_alone(self):
        repo = self.project()
        kept = {f"{FOLDER}/skills/mine/SKILL.md": skill("mine"), f"{FOLDER}/work/lessons/a.md": "# a\n",
                ".claude/skills/find-the-cause/SKILL.md": skill("find-the-cause")}
        for name, text in kept.items():
            repo.write(name, text)
        G1 = repo.init("up")
        (repo.coord / "version").write_text(json.dumps({"version": "0.0.1", "engine": "x"}), encoding="utf-8")
        repo.says("init", "up2")
        for name, text in kept.items():
            self.ok(repo.read(name) == text, f"{name} is as it was", repo.read(name))
        self.has("a private plan keeps its skills out of commits", repo.read(f"{FOLDER}/.gitignore"), "skills/")
        repo.write(f"{FOLDER}/project.md", "Plan shared: yes\n")
        repo.says("init", "up3")
        self.hasnt("a shared one commits them", repo.read(f"{FOLDER}/.gitignore"), "skills/")
        self.ok(G1 and "library" in runs.PARTS, "a run keeps our skills with its version", runs.PARTS)
        self.finish()


class Roles(Case):
    def test_builders_and_readers_come_from_the_agents_roles(self):
        # every domain role of that sort, and none of the three runners that take them on
        self.assertLessEqual({"backend-implementer", "frontend-builder", "test-engineer", "refactor-optimizer",
                              "dead-code-cleaner", "experiment-runner"}, agents.BUILDERS)
        self.assertLessEqual({"backend-reviewer", "frontend-reviewer", "ux-reviewer", "security-auditor",
                              "business-validator", "pr-reviewer", "methods-reviewer"}, agents.READERS)
        self.assertFalse({"builder", "reader", "planner"} & (agents.BUILDERS | agents.READERS))

    def test_the_built_list_is_read(self):
        core = self.base / "core"
        core.mkdir()
        (core / "roles.json").write_text(json.dumps({"builders": ["a"], "readers": ["b"]}), encoding="utf-8")
        self.assertEqual(({"a"}, {"b"}), agents.roles(self.base))

    def test_an_unbuilt_tree_asks_the_agents(self):
        for folder, name, role in (("agents", "one", "builder"), ("domains/d/roles", "two", "reader"),
                                   ("agents", "three", "other")):
            path = self.base / folder / f"{name}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'---\nname: "{name}"\nrole: {role}\n---\n', encoding="utf-8")
        self.assertEqual(({"one"}, {"two"}), agents.roles(self.base))


if __name__ == "__main__":
    unittest.main()
