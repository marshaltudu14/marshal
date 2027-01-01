"""What the build and every tool's generator share: names, tokens, front matter, files."""

import json
import re
from pathlib import Path

NAME_KEYS = ("package", "displayName", "command", "commandDescription")
# These two become folder and file names, so they may not leave their folder.
PATH_NAMES = ("package", "command")


class BuildError(Exception):
    pass


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BuildError("%s: %s" % (path, error))


def load_names(path):
    names = load_json(path)
    for key in NAME_KEYS:
        value = names.get(key)
        if not isinstance(value, str) or not value.strip():
            raise BuildError("name.json lacks %s" % key)
    for key in PATH_NAMES:
        if not re.match(r"^[a-z][a-z0-9-]*$", names[key]):
            raise BuildError("name.json: %s must be lower-case letters, digits and hyphens" % key)
    return names


def fill(text, names, where):
    text = (
        text.replace("{{command}}", names["command"])
        .replace("{{package}}", names["package"])
        .replace("{{folder}}", "." + names["package"])
        .replace("{{name}}", names["package"].upper())  # the name as it is read
    )
    if "{{" in text:
        raise BuildError("%s: {{ is left after the names were filled in" % where)
    return text


def read_text(path):
    return Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_json(path, value):
    write_text(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def source_files(folder):
    """The files of a source folder, without what running Python leaves behind."""
    return sorted(
        p
        for p in Path(folder).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    )


def copy_tree(source, target, names):
    for path in source_files(source):
        relative = path.relative_to(source)
        try:
            text = read_text(path)
        except UnicodeDecodeError:
            raise BuildError("%s: not a UTF-8 text file" % path)
        write_text(Path(target) / relative, fill(text, names, path))


def front_matter(path):
    """Return (fields, body) of a Markdown file; a file without front matter has no fields."""
    text = read_text(path)
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}, text
    fields = {}
    for line in match.group(1).split("\n"):
        key, colon, value = line.partition(":")
        if not colon or key != key.strip():
            continue
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] == '"':
            try:
                value = json.loads(value)
            except ValueError:
                value = value[1:-1]
        elif len(value) > 1 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        fields[key] = value
    return fields, text[match.end():].lstrip("\n")


def agent_files(src):
    """Every agent the package registers."""
    return [p for p in sorted(Path(src).glob("agents/*.md")) if p.name != "README.md"]


def role_files(src):
    """The roles of the domains: taken on by a runner, never registered as agents."""
    return sorted(Path(src).glob("domains/*/roles/*.md"))


# The only agents of the package: each takes on a role of a domain.
RUNNERS = ("builder", "reader", "planner")

ROLES = ("builder", "reader", "other")


def roles(src):
    """Who builds and who reads, for the engine, from each agent's role."""
    found = {"builders": [], "readers": []}
    every = agents(src) + [(path, front_matter(path)[0], "") for path in role_files(src)]
    taken = set()
    for path, fields, _ in every:
        if fields.get("name") in taken:
            raise BuildError("two agents or roles are named %s" % fields.get("name"))
        taken.add(fields.get("name"))
        role = fields.get("role")
        if role and role not in ROLES:
            raise BuildError("%s: unknown role %s" % (path, role))
        if role in ("builder", "reader") and fields["name"] not in RUNNERS:
            found[role + "s"].append(fields["name"])
    return found


def agents(src):
    """(path, fields, body) of every agent, one per name."""
    seen = {}
    for path in agent_files(src):
        fields, body = front_matter(path)
        for key in ("name", "description", "tier", "title", "stage"):
            if not fields.get(key):
                raise BuildError("%s: no %s" % (path, key))
        name = fields["name"]
        if name != path.stem or not re.match(r"^[a-z][a-z0-9-]*$", name):
            raise BuildError("%s: the name %s is not the file's name" % (path, name))
        if name in seen:
            raise BuildError("two agents are named %s" % name)
        seen[name] = (path, fields, body)
    return [seen[name] for name in sorted(seen)]
