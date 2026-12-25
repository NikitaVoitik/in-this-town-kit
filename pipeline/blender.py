"""Finding Blender, and stamping files so that we notice when they change."""

import hashlib
import os
import re
import shlex
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

from engine.timeline import FPS

RATE = 48000

PLACES = (
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "~/Applications/Blender.app/Contents/MacOS/Blender",
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe",
    "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe",
)


@lru_cache
def local():
    """The command for Blender on this computer: $BLENDER, or where it is usually installed."""
    if os.environ.get("BLENDER"):
        return shlex.split(os.environ["BLENDER"])
    found = shutil.which("blender") or next(
        (str(p) for p in (Path(x).expanduser() for x in PLACES) if p.exists()), None
    )
    if not found:
        raise SystemExit(
            "Blender is not installed, or not found. Install it from blender.org, or set BLENDER=/path/to/blender"
        )
    return [found]


def version(command):
    text = subprocess.run([*command, "--version"], capture_output=True, text=True).stdout
    m = re.search(r"Blender (\d+)\.(\d+)", text)
    return (int(m[1]), int(m[2])) if m else None


def stamp(path, shot=None):
    """The contents of a file as a short code. Of the voice track only the stretch under the shot counts, so that
    one new line does not mean building every scene again."""
    path = Path(path)
    a, b = 0, None
    if path.name == "voice.wav" and shot:
        a, b = (shot[k] * RATE // FPS * 3 for k in ("start", "end"))  # 3 bytes for each moment
    return _hash(path, path.stat().st_mtime_ns, a, b)


@lru_cache(None)
def _hash(path, changed, a, b):
    with path.open("rb") as f:
        f.seek(a)
        return hashlib.sha1(f.read(b - a if b else -1)).hexdigest()
