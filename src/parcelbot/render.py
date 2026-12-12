"""Draws a game on a surface with plain shapes and the project's own font."""

import pygame

from parcelbot.font import GLYPHS
from parcelbot.game import BATTERIES, HEIGHT, WIDTH, Game

TILE = 32
HUD = 32
SIZE = (WIDTH * TILE, HEIGHT * TILE + HUD)

FLOOR = (32, 36, 48)
WALL = (96, 104, 128)
ROBOT = (240, 176, 48)
EYE = (20, 20, 20)
BATTERY = (80, 200, 120)
TEXT = (235, 235, 235)


def text(surface: pygame.Surface, message: str, x: int, y: int, scale: int = 4) -> None:
    for position, character in enumerate(message):
        for index, bit in enumerate(GLYPHS[character]):
            if bit == "1":
                left = x + position * 4 * scale + index % 3 * scale
                surface.fill(TEXT, (left, y + index // 3 * scale, scale, scale))


def draw(surface: pygame.Surface, game: Game) -> None:
    surface.fill(FLOOR)
    for x, y in game.walls:
        surface.fill(WALL, (x * TILE + 1, HUD + y * TILE + 1, TILE - 2, TILE - 2))
    for x, y in game.batteries:
        surface.fill(BATTERY, (x * TILE + 10, HUD + y * TILE + 6, 12, 20))
        surface.fill(BATTERY, (x * TILE + 13, HUD + y * TILE + 3, 6, 3))
    left, top = game.robot[0] * TILE, HUD + game.robot[1] * TILE
    pygame.draw.circle(surface, ROBOT, (left + TILE // 2, top + TILE // 2), TILE // 2 - 3)
    surface.fill(EYE, (left + 10, top + 11, 4, 4))
    surface.fill(EYE, (left + 18, top + 11, 4, 4))
    text(surface, f"BATTERY {game.collected}/{BATTERIES}", 8, 6)
