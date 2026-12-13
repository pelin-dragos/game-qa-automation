"""Makes `docs/demo.gif`: the build playing the recorded replay of the whole game.

uv run python scripts/record_gif.py
"""

import sys
import tempfile
from pathlib import Path

from driver import Build
from PIL import Image
from screens import ROOT, replay

EVERY = 2  # one frame in two: half the size, still smooth enough to follow


def main() -> int:
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        build = Build([sys.executable, "-m", "parcelbot"], work)
        run = build.run(replay("whole-game"), frames=work / "frames")
        if run.code != 0:
            print(run.log)
            return 1
        paths = sorted((work / "frames").glob("*.png"))
        frames = [Image.open(path).convert("RGB") for path in paths[::EVERY] + paths[-1:]]
    # The game has a handful of flat colours: all of them fit one palette, exactly.
    found: set[tuple[int, ...]] = set()
    for frame in frames:
        for _, colour in frame.getcolors() or []:
            assert isinstance(colour, tuple)  # an RGB picture has three values per pixel
            found.add(colour)
    colours = sorted(found)
    palette = Image.new("P", (1, 1))
    palette.putpalette([channel for colour in colours for channel in colour])
    pictures = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    # Milliseconds per picture; the last one, the victory screen, stays for two seconds.
    durations = [70] * (len(pictures) - 1) + [2000]
    target = ROOT / "docs" / "demo.gif"
    pictures[0].save(target, save_all=True, append_images=pictures[1:], duration=durations, loop=0)
    print(f"{target}: {len(colours)} colours, {target.stat().st_size // 1024} KiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
