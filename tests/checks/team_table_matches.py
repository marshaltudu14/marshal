"""Team table: the README's table is the one the agents' title and stage make."""

from pathlib import Path

from . import NotThere, read, use_build

TITLE = "Team table"


def run(root):
    root = Path(root)
    use_build(root)
    import team_table
    from common import BuildError, agent_files, role_files

    if not agent_files(root / "src") and not role_files(root / "src"):
        raise NotThere("no agent and no role")
    try:
        readme = read(root / "README.md").replace("\r\n", "\n")
        if team_table.replace(readme, team_table.render(root / "src", readme)) != readme:
            return ["README.md: the team table differs from the agents; run the build"]
    except BuildError as error:
        return [str(error)]
    return []
