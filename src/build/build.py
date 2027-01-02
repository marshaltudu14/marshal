"""Make every tool's files from the one source.

    python src/build/build.py [package root]

Each tool folder under src/tools/ holds tool.json and generate.py. A generator is called as
generate(src, names, tool, out_root) and returns the parts it did not find. What it writes is
staged first, so that a failed build changes nothing and an unchanged file is not touched.
"""

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import team_table  # noqa: E402
from common import BuildError, agent_files, fill, load_json, load_names, read_text, role_files  # noqa: E402


class Report:
    def __init__(self):
        self.changed = []
        self.missing = []


def build(root):
    root = Path(root).resolve()
    src = root / "src"
    names = load_names(root / "name.json")
    report = Report()
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp)
        built = []
        for folder in sorted(p for p in (src / "tools").iterdir() if (p / "tool.json").is_file()):
            tool = load_json(folder / "tool.json")
            if tool.get("id") != folder.name:
                raise BuildError("%s: the id is not the folder's name" % folder)
            if not (folder / "generate.py").is_file():
                report.missing.append("%s: no generate.py, so no package for it" % folder.name)
                continue
            report.missing += _generate(folder, src, names, tool, staging)
            built.append(tool)
        _check_outputs(staging, built, names)
        readme = _readme(root, src, report)
        for tool in built:
            _mirror(staging / "dist" / tool["id"], root / "dist" / tool["id"], root, report)
        for path in sorted(staging.rglob("*")):
            relative = path.relative_to(staging)
            if path.is_file() and relative.parts[0] != "dist":
                _put(root / relative, path.read_bytes(), root, report)
        _drop_removed_tools(src, root, report)
        if readme is not None:
            _put(root / "README.md", readme.encode("utf-8"), root, report)
    report.missing = sorted(set(report.missing))
    return report


def _generate(folder, src, names, tool, staging):
    spec = importlib.util.spec_from_file_location("generate_" + folder.name.replace("-", "_"),
                                                  str(folder / "generate.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return list(module.generate(src, names, tool, staging) or [])


def _check_outputs(staging, tools, names):
    """A tool writes its own folder under dist/ and the other files its manifest lists."""
    listed = set()
    for tool in tools:
        for line in tool["outputs"]:
            listed.add(fill(line.split(" : ")[0], names, "tool.json of " + tool["id"]))
    own = tuple("dist/%s/" % tool["id"] for tool in tools)
    for path in staging.rglob("*"):
        relative = path.relative_to(staging).as_posix()
        if path.is_file() and relative not in listed and not relative.startswith(own):
            raise BuildError("%s is written but is in no tool's outputs" % relative)


def _readme(root, src, report):
    if not agent_files(src) and not role_files(src):
        report.missing.append("src/agents: no agent, so the README team table is left as it is")
        return None
    readme = read_text(root / "README.md")
    return team_table.replace(readme, team_table.render(src, readme))


def _put(path, content, root, report):
    if path.is_file() and path.read_bytes() == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    report.changed.append(path.relative_to(root).as_posix())


def _mirror(staged, target, root, report):
    """Make target hold exactly the staged files."""
    wanted = {p.relative_to(staged) for p in staged.rglob("*") if p.is_file()}
    if target.exists():
        for folder, _, files in os.walk(str(target), topdown=False):
            for name in files:
                path = Path(folder) / name
                if path.relative_to(target) not in wanted:
                    path.unlink()
                    report.changed.append(path.relative_to(root).as_posix())
            if not os.listdir(folder):
                os.rmdir(folder)
    for relative in sorted(wanted):
        _put(target / relative, (staged / relative).read_bytes(), root, report)


def _drop_removed_tools(src, root, report):
    dist = root / "dist"
    if not dist.is_dir():
        return
    for folder in sorted(p for p in dist.iterdir() if p.is_dir()):
        if not (src / "tools" / folder.name / "tool.json").is_file():
            with tempfile.TemporaryDirectory() as empty:
                _mirror(Path(empty), folder, root, report)


def main(argv):
    root = argv[1] if len(argv) > 1 else Path(__file__).resolve().parents[2]
    try:
        report = build(root)
    except BuildError as error:
        print("build failed: %s" % error)
        return 1
    print("%d file(s) changed" % len(report.changed))
    for part in report.missing:
        print("not there yet: " + part)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
