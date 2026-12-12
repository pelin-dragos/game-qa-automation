"""Command line of the build: played in a window, or driven by a replay with no window."""

import argparse
import hashlib
import logging
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from parcelbot.game import Game, parse_inputs
from parcelbot.render import SIZE, draw

log = logging.getLogger("parcelbot")
KEYS = {pygame.K_UP: "U", pygame.K_DOWN: "D", pygame.K_LEFT: "L", pygame.K_RIGHT: "R"}


def frame_hash(surface: pygame.Surface) -> str:
    return hashlib.sha256(pygame.image.tobytes(surface, "RGB")).hexdigest()


def replay(game: Game, moves: str, surface: pygame.Surface, frames: Path | None) -> str:
    """Runs the moves as fast as the machine can; returns the hash of all frames in order."""
    digest = hashlib.sha256()
    for number, move in enumerate(moves):
        game.step(move)
        draw(surface, game)
        digest.update(frame_hash(surface).encode())
        if frames is not None:
            pygame.image.save(surface, frames / f"{number:05}.png")
    return digest.hexdigest()


def play(game: Game, window: pygame.Surface) -> None:
    clock = pygame.time.Clock()
    while True:
        move = "."
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                move = KEYS.get(event.key, move)
        game.step(move)
        draw(window, game)
        pygame.display.flip()
        clock.tick(30)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="parcelbot")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--headless", action="store_true", help="no window; needs --inputs")
    parser.add_argument("--inputs", type=Path, help="replay file, one letter per frame")
    parser.add_argument("--frames", type=Path, help="folder to save every frame in")
    args = parser.parse_args(argv)
    if args.headless != (args.inputs is not None):
        parser.error("--headless and --inputs go together")

    logging.basicConfig(format="%(levelname)s %(message)s", level=logging.INFO, stream=sys.stdout)
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.display.init()
    try:
        window = pygame.display.set_mode(SIZE)
        game = Game(args.seed)
        log.info("start seed=%d", args.seed)
        if args.headless:
            moves = parse_inputs(args.inputs.read_text(encoding="utf-8"))
            if args.frames is not None:
                args.frames.mkdir(parents=True, exist_ok=True)
            started = time.perf_counter()
            digest = replay(game, moves, window, args.frames)
            seconds = time.perf_counter() - started
            log.info("replayed frames=%d seconds=%.3f", game.frame, seconds)
            log.info("end robot=%d,%d collected=%d", *game.robot, game.collected)
            log.info("frames sha256=%s", digest)
        else:
            play(game, window)
        return 0
    finally:
        pygame.display.quit()


if __name__ == "__main__":
    sys.exit(main())
