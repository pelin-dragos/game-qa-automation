"""Draws a game on a surface with plain shapes and the project's own font."""

import pygame

from parcelbot.font import GLYPHS
from parcelbot.game import HEIGHT, LIVES, MAIN_MENU, PARSED, PAUSE_MENU, WIDTH, Game, Screen

TILE = 32
HUD = 32
SIZE = (WIDTH * TILE, HEIGHT * TILE + HUD)

FLOOR = (32, 36, 48)
WALL = (96, 104, 128)
ROBOT = (240, 176, 48)
EYE = (20, 20, 20)
BATTERY = (80, 200, 120)
DRONE = (224, 82, 82)
EXIT_SHUT = (120, 88, 64)
EXIT_OPEN = (90, 170, 240)
TEXT = (235, 235, 235)
DIM = (140, 144, 160)


def text(
    surface: pygame.Surface,
    message: str,
    y: int,
    x: int | None = None,
    scale: int = 4,
    colour: tuple[int, int, int] = TEXT,
) -> None:
    """Draws a line; without `x` it is centred. Letters are three or five pixels wide."""
    widths = [len(GLYPHS[character]) // 5 for character in message]
    if x is None:
        x = (surface.get_width() - (sum(widths) + len(widths) - 1) * scale) // 2
    for character, width in zip(message, widths, strict=True):
        for index, bit in enumerate(GLYPHS[character]):
            if bit == "1":
                left, top = x + index % width * scale, y + index // width * scale
                surface.fill(colour, (left, top, scale, scale))
        x += (width + 1) * scale


def _cell(x: int, y: int) -> tuple[int, int]:
    return x * TILE, HUD + y * TILE


def _room(surface: pygame.Surface, game: Game) -> None:
    for x, y in game.level.walls:
        left, top = _cell(x, y)
        surface.fill(WALL, (left + 1, top + 1, TILE - 2, TILE - 2))
    left, top = _cell(*game.level.exit)
    colour = EXIT_SHUT if game.batteries else EXIT_OPEN
    surface.fill(colour, (left + 4, top + 4, TILE - 8, TILE - 8))
    surface.fill(FLOOR, (left + 10, top + 10, TILE - 20, TILE - 14))
    for x, y in game.batteries:
        left, top = _cell(x, y)
        surface.fill(BATTERY, (left + 10, top + 6, 12, 20))
        surface.fill(BATTERY, (left + 13, top + 3, 6, 3))
    for drone in game.drones:
        left, top = _cell(drone.x, drone.y)
        surface.fill(DRONE, (left + 6, top + 10, 20, 12))
        surface.fill(DRONE, (left + 2, top + 6, 10, 4))
        surface.fill(DRONE, (left + 20, top + 6, 10, 4))
    left, top = _cell(*game.robot)
    pygame.draw.circle(surface, ROBOT, (left + TILE // 2, top + TILE // 2), TILE // 2 - 3)
    surface.fill(EYE, (left + 10, top + 11, 4, 4))
    surface.fill(EYE, (left + 18, top + 11, 4, 4))


def _hud(surface: pygame.Surface, game: Game) -> None:
    total = len(PARSED[game.number].batteries)
    line = (
        f"LEVEL {game.number + 1}/{len(PARSED)} "
        f"BATTERY {total - len(game.batteries)}/{total} LIVES {game.lives}"
    )
    text(surface, line, 6, x=8)


def _menu(surface: pygame.Surface, items: tuple[str, ...], choice: int, top: int) -> None:
    for index, item in enumerate(items):
        chosen = index == choice
        label = f"> {item}  " if chosen else item
        text(surface, label, top + index * 40, colour=TEXT if chosen else DIM)


def draw(surface: pygame.Surface, game: Game) -> None:
    surface.fill(FLOOR)
    match game.screen:
        case Screen.MENU:
            text(surface, "PARCEL BOT", 56, scale=8, colour=ROBOT)
            _menu(surface, MAIN_MENU, game.choice, 160)
            text(surface, game.message, 300, colour=DRONE)
        case Screen.PLAYING:
            _room(surface, game)
            _hud(surface, game)
        case Screen.PAUSED:
            text(surface, "PAUSED", 72, scale=8)
            _hud(surface, game)
            _menu(surface, PAUSE_MENU, game.choice, 160)
            text(surface, game.message, 300, colour=BATTERY)
        case Screen.WON | Screen.LOST:
            won = game.screen is Screen.WON
            text(surface, "DELIVERED" if won else "GAME OVER", 110, scale=8)
            text(surface, f"LIVES LEFT {game.lives}/{LIVES}", 200)
            text(surface, "PRESS ENTER", 260, colour=DIM)
