"""Build and render many shots: several at a time, scenes ahead of the renders, blends at the end."""

import runpy
from concurrent.futures import ThreadPoolExecutor

from . import render as _render
from .scenes import build


def with_parts(film, shots, frames):
    """[(scene, its frames)]. A blended shot (`made_from`) needs its two halves instead of a scene of its own."""
    out = {}
    for s in shots:
        for k in s.get("made_from", [s["id"]]):
            out[k] = film.shots[k], frames and frames[s["id"]]
    return out.values()


def make(film, shots, kind, where, frames=None, force=False, builders=2):
    """Render these shots to out/<kind>. frames: {shot: [numbers]} if not all of them. Returns the folder of each shot."""
    problems = []

    def scene(shot):
        return build(film, shot, force)

    def picture(shot, key, numbers):
        return _render.render(film, shot, key.result(), kind, where, numbers)

    with ThreadPoolExecutor(builders) as build_pool, ThreadPoolExecutor(where.jobs) as render_pool:
        todo = with_parts(film, shots, frames)
        keys = {s["id"]: build_pool.submit(scene, s) for s, _ in todo}
        done = {s["id"]: render_pool.submit(picture, s, keys[s["id"]], numbers) for s, numbers in todo}
        for name, job in done.items():
            try:
                job.result()
            except SystemExit as e:
                problems.append(str(e))
            except Exception as e:
                problems.append(f"{name}: {type(e).__name__}: {e}")
    if problems:
        raise SystemExit("\n".join(problems))
    for s in shots:
        if "made_from" in s:
            blend(film, s, kind, frames and frames[s["id"]])
    return {s["id"]: film.out / kind / s["id"] for s in shots}


def blend(film, shot, kind, frames=None):
    """Run films/<film>/blends/<shot>.py: it gets the folders of the halves and the folder to write to."""
    parts = [film.out / kind / k for k in shot["made_from"]]
    out = film.out / kind / shot["id"]
    keys = " ".join((p / "scene.key").read_text() for p in parts) + str(frames)
    note = out / "scene.key"
    if note.exists() and note.read_text() == keys:
        return
    out.mkdir(parents=True, exist_ok=True)
    print(f"  blending {shot['id']}", flush=True)
    length = shot["end"] - shot["start"]
    runpy.run_path(
        str(film.folder / "blends" / f"{shot['id']}.py"),
        init_globals={"parts": parts, "out": out, "frames": frames or range(1, length + 1), "length": length},
    )
    note.write_text(keys)
