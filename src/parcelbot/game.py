"""The rules, with no drawing and no clock: the same seed and inputs give the same game."""

import random
from dataclasses import dataclass, field

WIDTH, HEIGHT = 16, 10
MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0), ".": (0, 0)}
BATTERIES = 5

Cell = tuple[int, int]


@dataclass
class Game:
    seed: int
    robot: Cell = (1, 1)
    collected: int = 0
    frame: int = 0
    walls: frozenset[Cell] = field(init=False)
    batteries: set[Cell] = field(init=False)

    def __post_init__(self) -> None:
        rng = random.Random(self.seed)
        border = {(x, y) for x in range(WIDTH) for y in (0, HEIGHT - 1)}
        border |= {(x, y) for x in (0, WIDTH - 1) for y in range(HEIGHT)}
        free = [
            (x, y)
            for x in range(1, WIDTH - 1)
            for y in range(1, HEIGHT - 1)
            if (x, y) != self.robot
        ]
        picked = rng.sample(free, 12 + BATTERIES)
        self.walls = frozenset(border | set(picked[:12]))
        self.batteries = set(picked[12:])

    def step(self, move: str) -> None:
        dx, dy = MOVES[move]
        target = (self.robot[0] + dx, self.robot[1] + dy)
        if target not in self.walls:
            self.robot = target
        if self.robot in self.batteries:
            self.batteries.remove(self.robot)
            self.collected += 1
        self.frame += 1


def parse_inputs(text: str) -> str:
    """The moves of a replay file; line breaks and spaces only make it readable."""
    moves = "".join(text.split())
    unknown = sorted(set(moves) - set(MOVES))
    if unknown:
        raise ValueError(f"unknown inputs: {''.join(unknown)}")
    return moves
