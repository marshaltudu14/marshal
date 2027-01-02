"""The Claude Code package: plugin manifest, marketplace list, one skill, agents and hooks.

Sources, read 2026-12-28, all under https://code.claude.com/docs/en/ :
skills, plugins-reference, plugins/create-marketplace, plugins/marketplace-reference, hooks, sub-agents,
and read 2027-01-02: plugins/manifest-reference, plugins/components, sub-agents (a subfolder of agents/ becomes
part of a plugin agent's name, so agents/ is flat).
"""

import json
import re

from common import (BuildError, agents, copy_tree, fill, front_matter, read_text, role_files,
                    roles, source_files, write_json, write_text)

ROOT = "${CLAUDE_PLUGIN_ROOT}"
LAUNCH = 'sh "%s/engine/launch"' % ROOT
HOOK_TIMEOUT = 10
MODELS = {"default": "sonnet", "strong": "opus"}
LICENSE = "Apache-2.0"
TERMS = ("LICENSE", "NOTICE")
# A part kept once in the core and put into the agents that need it.
INCLUDE = re.compile(r"<!-- include (\S+) -->\n")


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

    for part in ("core", "engine"):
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

    reading = _shared(src, "reading.md")
    building = _shared(src, "building.md")

    def head_of(fields, path):
        model = MODELS.get(fields["tier"])
        if not model:
            raise BuildError("%s: unknown tier %s" % (path, fields["tier"]))
        return {"name": fields["name"], "description": fill(fields["description"], names, path)}, model

    sent = _shared(src, "sent.md")
    # an agent of no domain
    for path, fields, body in agents(src):
        head, model = head_of(fields, path)
        write_text(out / "agents" / (fields["name"] + ".md"),
                   _front(head, "model: %s\n" % model)
                   + fill(body.replace("<!-- core -->", ROOT + "/core"), names, path))
    roles_of = set(role_files(src))
    for path in source_files(src / "domains") if (src / "domains").is_dir() else []:
        relative = path.relative_to(src / "domains")
        if "shared" in relative.parts:
            continue  # brought into the roles
        if path not in roles_of:
            write_text(out / "domains" / relative, fill(read_text(path), names, path))
            continue
        fields, body = front_matter(path)
        head, model = head_of(fields, path)
        more = "".join("%s: %s\n" % (key, fields[key]) for key in ("role", "tier", "brief", "reread") if key in fields)
        if reading and (fields.get("role") == "reader" or "When you read" in body):
            body = body.rstrip("\n") + "\n\n" + reading
        if building and fields.get("role") == "builder":
            body = body.rstrip("\n") + "\n\n" + building
        body = _included(src, body)
        write_text(out / "domains" / relative,
                   _front(head, more) + fill(body.replace("<!-- core -->", ROOT + "/core"), names, path))
        # The same role as an agent of its own. A reader edits nothing: the tool holds that.
        limits = "disallowedTools: Edit, NotebookEdit\n" if fields.get("role") == "reader" else ""
        if sent:
            body = body.rstrip("\n") + "\n\n" + sent.replace("<agent>", fields["name"])
        write_text(out / "agents" / (fields["name"] + ".md"),
                   _front(head, "model: %s\n%s" % (model, limits))
                   + fill(body.replace("<!-- core -->", ROOT + "/core"), names, path))
    return missing


def _shared(src, name):
    path = src / "agents" / "shared" / name
    return read_text(path) if path.is_file() else ""


def _included(src, body):
    """Each include line becomes that file's text, without its head, title, read line and way back."""
    def part(match):
        text = front_matter(src / match.group(1))[1]
        text = re.sub(r"\A# .*\n+(> \*\*Read when:\*\*.*\n+)?", "", text)
        return text.split("\n**Back to:**")[0].rstrip("\n") + "\n"
    return INCLUDE.sub(part, body)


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
        "- The domains are in `%s/domains/`." % ROOT,
        "- `orch <command>` in the steps runs as `%s <command>`." % LAUNCH,
        "- A role is the agent `{{package}}:<name>` and carries its own model and limits.",
    ]
    for capability, entry in tool["capabilities"].items():
        line = "- %s: %s" % (capability, entry["how"])
        if entry["whenMissing"]:
            line += " Otherwise: " + entry["whenMissing"]
        lines.append(line)
    lines.append("- " + tool["enforcement"]["userSees"])
    return fill("\n".join(lines) + "\n", names, "tool.json of " + tool["id"])
