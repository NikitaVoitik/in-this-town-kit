"""Runs inside Blender: turn shot scripts into scenes.   blender -b --factory-startup -P engine/build.py -- FILM SHOT [SHOT ...]"""

import json
import runpy
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.project import ASSETS, ROOT, USED, film  # noqa: E402
from engine.shot import Shot  # noqa: E402
from pipeline.blender import stamp  # noqa: E402
from pipeline.scenes import spec_key  # noqa: E402


def build(the_film, shot):
    s = Shot(the_film, shot)
    runpy.run_path(str(the_film.script(shot)), init_globals={"s": s})
    s.finish()
    receipt(the_film, shot)
    return s


def receipt(the_film, shot):
    """Write down what the scene was made from, so that it is built again when one of these files changes."""
    code = {Path(m.__file__) for m in list(sys.modules.values()) if getattr(m, "__file__", None)}
    files, spec = {}, the_film.shots[shot]
    for path in {*code, *USED, the_film.script(shot)}:
        if path.is_relative_to(ASSETS):
            files["assets/" + path.relative_to(ASSETS).as_posix()] = stamp(path, spec)
        elif path.is_relative_to(ROOT) and "pipeline" not in path.parts:
            files[path.relative_to(ROOT).as_posix()] = stamp(path, spec)
    made = {"spec": spec_key(spec), "files": dict(sorted(files.items()))}
    (the_film.out / "scenes" / f"{shot}.json").write_text(json.dumps(made, indent=1))


if __name__ == "__main__":
    name, *shots = sys.argv[sys.argv.index("--") + 1 :]
    failed = []
    for shot in shots:
        print("BUILD", shot, flush=True)
        try:
            build(film(name), shot)
        except Exception:
            traceback.print_exc()
            failed.append(shot)
    if failed:
        raise SystemExit(f"FAILED {' '.join(failed)}")
