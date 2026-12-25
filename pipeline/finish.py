"""Rendered frames + captions + sound -> one video."""

import os
import subprocess
from multiprocessing import Pool
from pathlib import Path

from PIL import Image

from engine.project import FPS
from engine.project import film as load_film

from .captions import Captions
from .grade import grade, pick

_state = {}


def frames(film, shot, kind):
    """The picture files of a shot in the order of the film."""
    folder = film.out / kind / shot["id"]
    first = shot.get("off", 0) + 1
    return [folder / f"f_{f:04d}.jpg" for f in range(first, first + shot["end"] - shot["start"])]


def _start(name, size, captions):
    film = load_film(name)
    _state.update(
        size=size, captions=Captions(film) if captions else None, grades={s["id"]: pick(film, s) for s in film.cut}
    )


def _frame(job):
    path, shot, t = job
    im = Image.open(path).convert("RGB")
    if im.size != _state["size"]:
        im = im.resize(_state["size"], Image.LANCZOS)
    im = grade(im, _state["grades"][shot])
    if _state["captions"]:
        im = _state["captions"].draw(im, t)
    return im.tobytes()


def finish(film, shots, kind, out, sound, captions=True):
    """shots: neighbours in the film. kind: the folder with their frames (draft or final)."""
    jobs, missing = [], []
    for s in shots:
        for i, path in enumerate(frames(film, s, kind)):
            if not path.exists():
                missing.append(f"{s['id']} {path.name}")
            jobs.append((str(path), s["id"], (s["start"] + i) / FPS))
    if missing:
        raise SystemExit(
            f"{len(missing)} pictures are missing, the first is {missing[0]}. Render again, or ask `town check`."
        )
    size = Image.open(jobs[0][0]).size
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{size[0]}x{size[1]}",
        "-r",
        str(FPS),
        "-i",
        "-",
    ]
    command += ["-ss", str(shots[0]["start"] / FPS), "-t", str(len(jobs) / FPS), "-i", str(sound)]
    command += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    command += ["-vf", "scale=out_color_matrix=bt709:out_range=tv"]
    command += ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    command += ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)]
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    workers = max(1, (os.cpu_count() or 2) // 2)
    with Pool(workers, _start, (film.name, size, captions)) as pool:
        for picture in pool.imap(_frame, jobs, chunksize=6):
            encoder.stdin.write(picture)
    encoder.stdin.close()
    if encoder.wait():
        raise SystemExit("ffmpeg could not write the video")
    print(f"video: {out}, {len(jobs) / FPS:.1f} s, {size[0]}x{size[1]}")
    return out
