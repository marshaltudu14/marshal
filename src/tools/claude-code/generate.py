"""The Claude Code package: plugin manifest, marketplace list, one skill, agents and hooks.

Sources, read 2026-12-28, all under https://code.claude.com/docs/en/ :
skills, plugins-reference, plugins/create-marketplace, plugins/marketplace-reference, hooks, sub-agents.
"""

import json
import re

from common import (BuildError, agents, copy_tree, fill, front_matter, read_text, roles,
                    write_json, write_text)

ROOT = "${CLAUDE_PLUGIN_ROOT}"
LAUNCH = 'sh "%s/engine/launch"' % ROOT
HOOK_TIMEOUT = 10
MODELS = {"default": "sonnet", "strong": "opus"}
LICENSE = "Apache-2.0"
TERMS = ("LICENSE", "NOTICE")
# Before anything else a reviewer reads how a review is run.
FIRST = ("**%sFirst, before any other file, read `%s/core/05-stages/review-rounds.md` and follow it.** It is "
         "the one home of how a review is run: what counts as a fault and what your report owes; sending, "
         "recording and mending are the lead's. Do not read only the surface of your unit.\n\n")


def generate(src, names, tool, out_root):
    missing = []
    out = out_root / "dist" / tool["id"]
    package = names["package"]
    description = names["commandDescription"]
    owner = {"name": names["displayName"]}

    write_json(out / ".claude-plugin" / "plugin.json", {
        "name": package,
        "displayName": names["displayName"],
        "version": read_text(src / "build" / "VERSION").strip(),
        "description": description,
        "author": owner,
        "license": LICENSE,
    })
    write_json(out_root / ".claude-plugin" / "marketplace.json", {
        "name": package,
        "description": description,
        "owner": owner,
        "plugins": [{"name": package, "source": "./dist/" + tool["id"], "description": description}],
    })
    write_json(out / "hooks" / "hooks.json", {"hooks": _hooks(tool)})

    for part in ("core", "kinds", "engine"):
        if (src / part).is_dir():
            copy_tree(src / part, out / part, names)
        else:
            missing.append("src/%s: not there, so the package does not carry it" % part)
    # Under library/, not skills/, so that none of them is one of the tool's own skills.
    if (src / "library").is_dir():
        copy_tree(src / "library", out / "library", names)
    write_json(out / "core" / "roles.json", roles(src))
    if not (src / "engine" / "launch").is_file():
        missing.append("src/engine/launch: not there, so no hook can run")

    # An install copies only this tool's folder, so the terms travel in it.
    for name in TERMS:
        source = src.parent / name
        if source.is_file():
            write_text(out / name, read_text(source))
        else:
            missing.append("%s: not there, so the package does not carry it" % name)

    router = src / "core" / "router.md"
    if router.is_file():
        write_text(out / "skills" / names["command"] / "SKILL.md", _skill(router, names, tool))
    else:
        missing.append("src/core/router.md: not there, so there is no command and skill")

    shared = src / "agents" / "shared" / "reading.md"
    reading = read_text(shared) if shared.is_file() else ""
    for path, fields, body in agents(src):
        if reading and (fields.get("role") == "reader" or "When you read" in body):
            when = "" if fields.get("role") == "reader" else "When you are sent to review: "
            body = FIRST % (when, ROOT) + body.rstrip("\n") + "\n\n" + reading
        model = MODELS.get(fields["tier"])
        if not model:
            raise BuildError("%s: unknown tier %s" % (path, fields["tier"]))
        head = {"name": fields["name"], "description": fill(fields["description"], names, path)}
        write_text(out / "agents" / (fields["name"] + ".md"),
                   _front(head, "model: %s\n" % model) + fill(body, names, path))
    return missing


def _hooks(tool):
    events = {}
    for hook in tool["enforcement"]["hooks"]:
        group = {"hooks": [{
            "type": "command",
            "command": "%s %s" % (LAUNCH, hook["engine"]),
            "shell": "bash",
            "timeout": HOOK_TIMEOUT,
        }]}
        if hook["matcher"]:
            group = dict(matcher=hook["matcher"], **group)
        events.setdefault(hook["event"], []).append(group)
    return events


def _front(fields, extra=""):
    lines = "".join("%s: %s\n" % (k, json.dumps(v, ensure_ascii=False)) for k, v in fields.items())
    return "---\n%s%s---\n\n" % (lines, extra)


def _skill(router, names, tool):
    """The router, as both the typed command and the skill the agent may load."""
    fields, body = front_matter(router)
    head = {"name": names["command"], "description": names["commandDescription"]}
    if fields.get("argument-hint"):
        head["argument-hint"] = fill(fields["argument-hint"], names, router)
    note = _on_this_tool(tool, names)
    return _front(head) + note + "\n" + _links_into_core(fill(body, names, router))


def _links_into_core(body):
    """The router's relative links, seen from the skill's own folder."""
    return re.sub(r"\]\((?![a-z]+:|#|/|\$)", "](%s/core/" % ROOT, body)


def _on_this_tool(tool, names):
    lines = [
        "## On this tool",
        "",
        "- The steps are in `%s/core/`; paths below are relative to it, or to the run's own copy." % ROOT,
        "- The kinds of project are in `%s/kinds/`." % ROOT,
        "- `orch <command>` in the steps runs as `%s <command>`." % LAUNCH,
    ]
    for capability, entry in tool["capabilities"].items():
        line = "- %s: %s" % (capability, entry["how"])
        if entry["whenMissing"]:
            line += " Otherwise: " + entry["whenMissing"]
        lines.append(line)
    lines.append("- " + tool["enforcement"]["userSees"])
    return fill("\n".join(lines) + "\n", names, "tool.json of " + tool["id"])
