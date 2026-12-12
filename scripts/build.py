"""Packages the game as a player would get it: a folder with an executable."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build(work: Path) -> Path:
    """Returns the path of the built executable."""
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--log-level=WARN",
            "--name=parcelbot",
            f"--paths={ROOT / 'src'}",
            f"--distpath={work / 'dist'}",
            f"--workpath={work / 'build'}",
            f"--specpath={work / 'build'}",
            str(ROOT / "src" / "parcelbot" / "__main__.py"),
        ],
        check=True,
    )
    name = "parcelbot.exe" if sys.platform == "win32" else "parcelbot"
    return work / "dist" / "parcelbot" / name


if __name__ == "__main__":
    print(build(ROOT))
