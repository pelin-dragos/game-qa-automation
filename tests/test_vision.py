"""The eyes are tested before what they report is believed."""

import numpy as np
import vision


def blank(width: int = 64, height: int = 64) -> vision.Image:
    return np.full((height, width, 3), 40, dtype=np.uint8)


def test_identical_pictures_have_no_difference() -> None:
    assert vision.compare(blank(), blank()) is None


def test_one_changed_pixel_is_found_and_marked() -> None:
    actual = blank()
    actual[10, 20] = (41, 40, 40)
    difference = vision.compare(blank(), actual)
    assert difference is not None
    assert str(difference) == "1 pixels differ, within 1x1 at 20,10"
    assert difference.picture.shape == (64, 64 * 3 + 16, 3)


def test_a_sprite_is_found_over_another_background_and_nowhere_else() -> None:
    sprite = blank(8, 8)
    sprite[2:6, 3:5] = (0, 200, 0)
    frame = blank()
    frame[0:8, 0:8] = (90, 90, 90)  # something else around the shape
    frame[2:6, 3:5] = (0, 200, 0)
    frame[32:40, 16:24] = sprite
    assert vision.find(frame, sprite) == [(0, 0), (16, 32)]
    frame[32 + 2, 16 + 3] = (0, 150, 0)
    assert vision.find(frame, sprite) == [(0, 0)]


def test_a_top_bar_with_an_unknown_shape_says_so() -> None:
    frame = blank()
    frame[6:26, 8:20] = 235
    bar = np.zeros((20, 12), dtype=bool)
    assert vision.read_hud(frame, {"I": np.ones((20, 12), dtype=bool)}) == "I"
    assert vision.read_hud(frame, {"I": bar}) == "?"
    assert vision.read_hud(blank(), {}) == ""
