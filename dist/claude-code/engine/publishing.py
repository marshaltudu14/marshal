"""The commands that publish or deploy something in any project. The project facts add their own."""

from __future__ import annotations

import re

from shellwords import mask, runs

# flags and their values between a program and what it is told to do
_F = r"(?:\s+-{1,2}[\w-]+(?:=\S+|\s+(?!-)[\w./:@-]+)??)*?\s+"
_DEFAULTS = (
    r"\b(?:sam|serverless|sls|firebase|netlify|fly|flyctl|kamal|heroku|railway)" + _F + r"(?:deploy|up)\b",
    r"\b(?:cdk|pulumi)" + _F + r"(?:deploy|destroy|up)\b",
    r"\bwrangler" + _F + r"(?:deploy|publish)\b",
    r"\bvercel\b[^;&|\n]*?\s--prod(?:uction)?\b",
    r"\bvercel" + _F + r"promote\b",
    r"\bterraform" + _F + r"(?:apply|destroy)\b",
    r"\bkubectl" + _F + r"(?:apply|create|delete|replace|patch|set|scale|rollout\s+(?:restart|undo))\b",
    r"\bhelm" + _F + r"(?:install|upgrade|uninstall|rollback|push)\b",
    r"\b(?:docker|podman)" + _F + r"(?:image\s+|compose\s+)?push\b",
    r"\bdocker\s+(?:buildx\s+)?build\b[^;&|\n]*?\s--push\b",
    r"\bgh" + _F + r"(?:release\s+(?:create|upload)|workflow\s+run)\b",
    r"\b(?:npm|pnpm|yarn|bun)" + _F + r"(?:(?:run|npm)\s+)?(?:publish|deploy|release)\b",
    r"\b(?:twine\s+upload|(?:poetry|uv|flit|hatch|cargo)\s+publish|gem\s+push|(?:dotnet\s+)?nuget\s+push)\b",
    r"\b(?:mvnw?|gradlew?)\b[^;&|\n]*?\s(?:deploy|publish\w*)\b",
    r"\b(?:butler\s+push|eas\s+(?:submit|update)|fastlane\s+(?:(?:ios|android)\s+)?(?:release|deploy|beta))\b",
    r"\b(?:gcloud|az)\s+(?:[\w-]+\s+){0,3}deploy\b",
    r"\baws\s+(?:cloudformation\s+(?:deploy|create-stack|update-stack)|lambda\s+update-function-\w+|"
    r"ecs\s+update-service)\b",
)
_REHEARSAL = re.compile(r"(?:^|\s)(?:--dry-run(?:=(?:client|server|true))?|--help)(?=\s|$)")


def _pattern(text: str) -> str:
    """A project's pattern; one that is no valid pattern is taken as the words it is."""
    try:
        re.compile(text)
    except re.error:
        return re.escape(text)
    return text


def deployment(command: str, patterns: list[str]) -> str:
    """The words of a command that publish or deploy, "" when none do."""
    masked = mask(command)
    for pattern in patterns:  # the project's own are held as written
        found = runs(command, _pattern(pattern))
        if found:
            return found.group(0).strip(" ;&|(\n")
    for part in re.split(r"(?<=[;&|\n(])", masked):
        start = masked.index(part) if part else 0
        piece = command[start:start + len(part)]
        for pattern in _DEFAULTS:
            found = runs(piece, pattern)
            if found and not _REHEARSAL.search(mask(piece)):
                return found.group(0).strip(" ;&|(\n")
    return ""
