"""Each screen looks exactly as approved. A change on purpose is approved by a command."""

from pathlib import Path

import pytest
import vision
from driver import Build
from screens import BASELINES, ROOT, SHOTS, take


@pytest.mark.parametrize("name", SHOTS)
def test_the_screen_matches_its_approved_picture(game: Build, tmp_path: Path, name: str) -> None:
    actual = vision.load(take(game, name, tmp_path / "frames"))
    difference = vision.compare(vision.load(BASELINES / "screens" / f"{name}.png"), actual)
    if difference is not None:
        picture = ROOT / "reports" / "diff" / f"{name}.png"
        vision.save(picture, difference.picture)
        pytest.fail(f"{name}: {difference}; expected, actual and marked in {picture}")
