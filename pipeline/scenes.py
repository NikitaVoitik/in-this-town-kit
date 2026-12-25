"""Building scenes: run Blender on the shot scripts, and only where something has changed."""

import hashlib
import json
import os
import subprocess

from engine.project import ASSETS, ROOT

from . import blender


def spec_key(shot):
    return hashlib.sha1(json.dumps(shot, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def fresh(film, shot):
    """Is the scene newer than everything it was made from? The build wrote down what that is (engine/build.py)."""
    receipt = film.out / "scenes" / f"{shot['id']}.json"
    if not receipt.exists() or not receipt.with_suffix(".blend").exists():
        return False
    made = json.loads(receipt.read_text())
    if made["spec"] != spec_key(shot):
        return False
    for name, stamp in made["files"].items():
        path = (ASSETS if name.startswith("assets/") else ROOT) / name.removeprefix("assets/")
        if not path.exists() or blender.stamp(path, shot) != stamp:
            return False
    return True


def build(film, shot, force=False):
    """Make out/scenes/<shot>.blend. Returns a key that changes with the scene."""
    receipt = film.out / "scenes" / f"{shot['id']}.json"
    if force or not fresh(film, shot):
        log = film.out / "logs" / f"build_{shot['id']}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        print(f"  building {shot['id']}", flush=True)
        with log.open("w") as f:
            command = [
                *blender.local(),
                "-b",
                "--factory-startup",
                "-P",
                str(ROOT / "engine/build.py"),
                "--",
                film.name,
                shot["id"],
            ]
            done = subprocess.run(
                command, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, "TOWN_FILM": film.name}
            )
        if done.returncode or not receipt.exists():
            lines = [x for x in log.read_text(errors="replace").splitlines() if x.strip()]
            raise SystemExit(
                f"{shot['id']} could not be built:\n    " + "\n    ".join(lines[-12:]) + f"\n  everything: {log}"
            )
    return hashlib.sha1(receipt.read_bytes()).hexdigest()
