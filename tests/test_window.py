"""The loop a player sits at, fed with key presses instead of a keyboard."""

import io
from collections.abc import Iterator

import pygame
import pytest

from parcelbot.__main__ import play
from parcelbot.game import PARSED, Game, Screen, parse_inputs
from parcelbot.render import SIZE


def test_keys_start_move_and_pause(monkeypatch: pytest.MonkeyPatch) -> None:
    def press(key: int) -> list[pygame.event.Event]:
        return [pygame.event.Event(pygame.KEYDOWN, key=key)]

    batches: Iterator[list[pygame.event.Event]] = iter(
        [
            press(pygame.K_RETURN),
            press(pygame.K_RIGHT),
            press(pygame.K_a),  # a key the game does not use
            press(pygame.K_ESCAPE),
            [pygame.event.Event(pygame.QUIT)],
        ]
    )
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        window = pygame.display.set_mode(SIZE)
        monkeypatch.setattr(pygame.event, "get", lambda: next(batches))
        game = Game()
        record = io.StringIO()
        play(game, window, record)
    finally:
        pygame.display.quit()
    start = PARSED[0].start
    assert (game.screen, game.robot) == (Screen.PAUSED, (start[0] + 1, start[1]))

    # The recording, played again, ends where the game did.
    again = Game()
    for key in parse_inputs(record.getvalue()):
        again.step(key)
    assert (again.screen, again.robot, again.frame) == (game.screen, game.robot, game.frame)
