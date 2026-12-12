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
from parcelbot.save import SaveFile

log = logging.getLogger("parcelbot")
KEYS = {
    pygame.K_UP: "U",
    pygame.K_DOWN: "D",
    pygame.K_LEFT: "L",
    pygame.K_RIGHT: "R",
    pygame.K_RETURN: "E",
    pygame.K_p: "P",
    pygame.K_ESCAPE: "P",
}
CRASHED = 70  # exit code of an unexpected error


def frame_hash(surface: pygame.Surface) -> str:
    return hashlib.sha256(pygame.image.tobytes(surface, "RGB")).hexdigest()


def replay(game: Game, keys: str, surface: pygame.Surface, frames: Path | None) -> str:
    """Runs the inputs as fast as the machine can; returns the hash of all frames in order."""
    digest = hashlib.sha256()
    for number, key in enumerate(keys):
        game.step(key)
        if game.quit:
            break
        draw(surface, game)
        digest.update(frame_hash(surface).encode())
        if frames is not None:
            pygame.image.save(surface, frames / f"{number:05}.png")
    return digest.hexdigest()


def play(game: Game, window: pygame.Surface) -> None:
    pygame.key.set_repeat(160, 110)
    clock = pygame.time.Clock()
    while not game.quit:
        key = "."
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                key = KEYS.get(event.key, key)
        game.step(key)
        draw(window, game)
        pygame.display.flip()
        clock.tick(30)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="parcelbot")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--headless", action="store_true", help="no window; needs --inputs")
    parser.add_argument("--inputs", type=Path, help="replay file, one letter per frame")
    parser.add_argument("--save", type=Path, default=Path("parcelbot-save.json"))
    parser.add_argument("--frames", type=Path, help="folder to save every frame in")
    args = parser.parse_args(argv)
    if args.headless != (args.inputs is not None):
        parser.error("--headless and --inputs go together")

    logging.basicConfig(format="%(levelname)s %(message)s", level=logging.INFO, stream=sys.stdout)
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.display.init()
    game = None
    try:
        window = pygame.display.set_mode(SIZE)
        game = Game(args.seed, SaveFile(args.save))
        log.info("start seed=%d", args.seed)
        if args.headless:
            keys = parse_inputs(args.inputs.read_text(encoding="utf-8"))
            if args.frames is not None:
                args.frames.mkdir(parents=True, exist_ok=True)
            started = time.perf_counter()
            digest = replay(game, keys, window, args.frames)
            seconds = time.perf_counter() - started
            log.info("replayed frames=%d seconds=%.3f", game.frame, seconds)
            log.info(
                "end screen=%s level=%d lives=%d robot=%d,%d",
                game.screen,
                game.number + 1,
                game.lives,
                *game.robot,
            )
            log.info("frames sha256=%s", digest)
        else:
            play(game, window)
        return 0
    except ValueError as error:
        log.error("%s", error)
        return 2
    except Exception:
        # The seed and the frame are what a replay needs to reach the same crash.
        log.exception("crash seed=%d frame=%d", args.seed, game.frame if game else 0)
        return CRASHED
    finally:
        pygame.display.quit()


if __name__ == "__main__":
    sys.exit(main())
