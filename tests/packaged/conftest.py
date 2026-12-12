import os
from pathlib import Path

import pytest
from build import build as package
from driver import Build


@pytest.fixture(scope="session")
def executable(tmp_path_factory: pytest.TempPathFactory) -> str:
    """The build under test: the one named by PARCELBOT_BUILD, or a fresh one."""
    given = os.environ.get("PARCELBOT_BUILD")
    return given or str(package(tmp_path_factory.mktemp("package")))


@pytest.fixture
def game(executable: str, tmp_path: Path) -> Build:
    return Build([executable], tmp_path)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    here = Path(__file__).parent
    for item in items:
        if here in item.path.parents:
            item.add_marker("build")
