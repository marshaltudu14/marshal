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
    try:
        load_names(root / "name.json")
    except BuildError as error:
        found.append(str(error))
    return found
