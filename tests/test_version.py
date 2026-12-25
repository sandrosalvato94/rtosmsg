import tomllib
from pathlib import Path

import rtosmsg

PYPROJECT = Path(__file__).parent.parent / "pyproject.toml"


def test_version_matches_pyproject():
    with PYPROJECT.open("rb") as file:
        project = tomllib.load(file)["project"]

    assert rtosmsg.__version__ == project["version"]
