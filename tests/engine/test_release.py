"""What a run holds as a release: the usual publishing and deploying commands, whatever the facts add."""

import json
import unittest
from unittest import mock

from harness import FOLDER, Case, Repo  # first: it puts the engine on the path

import merging

UNKNOWN = ("Base branch: [unknown]\nRelease branches: [unknown]\nRelease commands: [unknown]\n"
           "Deployed database commands: [unknown - none found]\nHeavy commands: unknown\n")
RELEASES = (
    "git push origin HEAD", "git push -u origin HEAD", "git push origin @", "git push --all origin",
    "git push --mirror", "git push --tags", "git push origin v1.0.0",
    "npm publish", "pnpm publish -r", "yarn npm publish", "bun publish", "npm run deploy", "yarn release",
    "vercel --prod", "npx vercel deploy --prod", "pnpm dlx vercel --prod", "vercel promote x",
    "netlify deploy", "firebase deploy", "fly deploy", "wrangler deploy",
    "cdk deploy", "npx cdk deploy --all", "cdk destroy", "sam deploy", "serverless deploy",
    "terraform apply", "terraform destroy", "pulumi up",
    "kubectl apply -f k.yml", "kubectl -n prod apply -f k.yml", "helm upgrade api ./chart",
    "docker push x/y:1", "docker buildx build --push .", "docker compose push",
    "gh release create v1", "gh workflow run deploy.yml",
    "twine upload dist/*", "python -m twine upload dist/*", "poetry publish", "uv publish", "cargo publish",
    "gem push x.gem", "dotnet nuget push x.nupkg", "mvn -B deploy", "./gradlew publish",
    "butler push build me/game:win", "eas submit -p ios", "gcloud run deploy api",
    "cd app && npm publish", "sudo docker push x/y",
)
FREE = (
    "npm test", "python -m pytest", "git push origin feat/x", "git push -u origin feat/x",
    "git push --dry-run origin main", "npm publish --dry-run", "cargo publish --dry-run", "npm run build",
    "terraform plan", "kubectl get pods", "docker build .", "gh release view v1", "vercel dev",
    "git commit -m 'npm publish next'", "grep -r 'vercel --prod' docs", "cdk synth", "mvn test",
)


class Releases(Case):
    def project(self, facts=""):
        repo = Repo(self.base, f"p{len(list(self.base.iterdir()))}",
                    {f"{FOLDER}/project.md": facts} if facts else None)
        run = repo.init("a")
        repo.says("bind", "sid", run, me=run)
        repo.git("checkout", "-q", "-b", "feat/x")
        return repo

    def held(self, repo, command):
        return "needs the user's word" in repo.hook("Bash", "sid", {"command": command})

    def test_the_usual_releases_are_held_and_everyday_commands_are_not(self):
        repo = self.project()
        for command in RELEASES:
            if command not in ("git push origin HEAD", "git push -u origin HEAD", "git push origin @"):
                self.ok(self.held(repo, command), f"held: {command}")
        for command in FREE + ("git push origin HEAD",):
            self.ok(not self.held(repo, command), f"free: {command}")
        repo.git("checkout", "-q", "main")
        for command in ("git push origin HEAD", "git push -u origin HEAD", "git push origin @"):
            self.ok(self.held(repo, command), f"held on main: {command}")
        self.finish()

    def test_an_unknown_fact_is_no_pattern(self):
        repo = self.project(UNKNOWN)
        for command in ("npm test", "python -m pytest", "git push origin feat/x", "ls unknown"):
            out = repo.hook("Bash", "sid", {"command": command})
            self.ok('"deny"' not in out, f"free: {command}", out)
        self.ok(self.held(repo, "git push origin main"), "main stays held")
        self.finish()

    def test_project_settings_add_to_the_defaults(self):
        repo = self.project("Release branches: live [assumed]\nRelease commands: ship-it, [unknown], (\n"
                            "Deployed database commands: prod-sql\n")
        for command in ("git push origin live", "git push origin main", "git push origin master",
                        "./ship-it", "npm publish", "prod-sql up"):
            self.ok(self.held(repo, command), f"held: {command}")
        self.finish()

    def merge(self, repo, view, command="gh pr merge feat/x --squash"):
        with mock.patch.object(merging, "view", lambda args, cwd: view):
            return repo.hook("Bash", "sid", {"command": command})

    def test_a_merge_needs_a_persons_approval_or_the_users_word(self):
        repo = self.project()
        person = {"state": "APPROVED", "author": {"login": "maria"}}
        bot = {"state": "APPROVED", "author": {"login": "review[bot]"}}
        for label, view in (("no answer", None), ("nobody approved", {"reviewDecision": "", "latestReviews": []}),
                            ("only a program", {"reviewDecision": "APPROVED", "latestReviews": [bot]}),
                            ("changes asked", {"reviewDecision": "CHANGES_REQUESTED", "latestReviews": [person]})):
            self.has(label, self.merge(repo, view), "needs the user's word")
        approved = {"reviewDecision": "APPROVED", "latestReviews": [person]}
        self.hasnt("a person approved", self.merge(repo, approved), "needs the user's word")
        for command in ("gh -R o/r pr merge feat/x", "gh api -X PUT repos/o/r/pulls/7/merge"):
            self.has(command, self.merge(repo, None, command), "needs the user's word")
        self.hasnt("asking whether it is merged", self.merge(repo, None, "gh api repos/o/r/pulls/7/merge"), "deny")
        self.finish()


if __name__ == "__main__":
    unittest.main()
