"""Manifests: each kind.json and tool.json matches its schema, name.json lacks no name, and each
agent has a role."""

import json
import re
from pathlib import Path

from . import need, read, use_build

TITLE = "Manifests"
TYPES = {"object": dict, "array": list, "string": str}


def shape(value, schema, where, root_schema, found):
    """The part of JSON Schema that the two schemas use."""
    if "$ref" in schema:
        schema = root_schema["$defs"][schema["$ref"].rsplit("/", 1)[1]]
    expected = TYPES.get(schema.get("type"))
    if expected and not isinstance(value, expected):
        found.append("%s: not of type %s" % (where, schema["type"]))
        return
    if "enum" in schema and value not in schema["enum"]:
        found.append("%s: %r is not one of %s" % (where, value, ", ".join(schema["enum"])))
    if "pattern" in schema and not re.search(schema["pattern"], value):
        found.append("%s: %r does not match %s" % (where, value, schema["pattern"]))
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                found.append("%s: %s is missing" % (where, key))
        properties = schema.get("properties", {})
        for key, child in value.items():
            if key in properties:
                shape(child, properties[key], "%s.%s" % (where, key), root_schema, found)
            elif schema.get("additionalProperties") is False:
                found.append("%s: %s is not a known field" % (where, key))
    if isinstance(value, list) and "items" in schema:
        for index, child in enumerate(value):
            shape(child, schema["items"], "%s[%d]" % (where, index), root_schema, found)


MOST_DESCRIPTION = 200


def _domains(root, shape, front_matter, agents):
    """Each domain.json matches its schema and sends only roles that exist; each role has a sort, a short
    line that names a neighbour, and a name nobody else has."""
    registered = {p.stem for p in agents}
    every = sorted((root / "src" / "domains").glob("*/roles/*.md"))
    stems = [p.stem for p in every]
    names = registered | set(stems)
    found = []
    schema = json.loads(read(root / "schema" / "domain.schema.json"))
    for path in sorted((root / "src" / "domains").glob("*/domain.json")):
        where = path.relative_to(root).as_posix()
        try:
            value = json.loads(read(path))
        except ValueError as error:
            found.append("%s: %s" % (where, error))
            continue
        shape(value, schema, where, schema, found)
        if value.get("id") != path.parent.name:
            found.append("%s: the id is not the folder's name" % where)
        for field in ("readers", "team"):
            found += ["%s: %s names no role %s" % (where, field, row.get("agent"))
                      for row in value.get(field, []) if row.get("agent") not in stems]
    for role in every:
        where = role.relative_to(root).as_posix()
        fields = front_matter(role)[0]
        description = fields.get("description", "")
        if fields.get("name") != role.stem or stems.count(role.stem) > 1 or role.stem in registered:
            found.append("%s: the name is not the file's, or is taken" % where)
        if fields.get("role") not in ("builder", "reader", "other"):
            found.append("%s: no role (builder, reader, other)" % where)
        found += ["%s: no %s" % (where, key) for key in ("tier", "title", "stage") if not fields.get(key)]
        if not 0 < len(description) <= 250:
            found.append("%s: the description is empty or over 250 characters" % where)
        if path_domain(role) != "software" and (len(description) > MOST_DESCRIPTION
                                                or len(list(role.parent.glob("*.md"))) > 1
                                                and not any(n in description for n in names - {role.stem})):
            found.append("%s: the description is over %d characters or names no neighbour" % (where, MOST_DESCRIPTION))
    return found


def path_domain(role):
    return role.parent.parent.name


def run(root):
    root = Path(root)
    found = []
    for folders, manifest in (("kinds", "kind"), ("tools", "tool")):
        need(root, "schema/%s.schema.json" % manifest)
        schema = json.loads(read(root / "schema" / (manifest + ".schema.json")))
        for folder in sorted(p for p in (root / "src" / folders).iterdir() if p.is_dir()):
            if folder.name == "__pycache__":
                continue
            where = "src/%s/%s/%s.json" % (folders, folder.name, manifest)
            try:
                value = json.loads(read(folder / (manifest + ".json")))
            except (OSError, ValueError) as error:
                found.append("%s: %s" % (where, error))
                continue
            shape(value, schema, where, schema, found)
            if value.get("id") != folder.name:
                found.append("%s: the id is not the folder's name" % where)
    use_build(root)
    from common import ROLES, BuildError, agent_files, front_matter, load_names

    for path in agent_files(root / "src"):
        if front_matter(path)[0].get("role") not in ROLES:
            found.append("%s: no role (%s)"
                         % (path.relative_to(root).as_posix(), ", ".join(ROLES)))
    found += _domains(root, shape, front_matter, agent_files(root / "src"))
    try:
        load_names(root / "name.json")
    except BuildError as error:
        found.append(str(error))
    return found
