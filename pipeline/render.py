"""Rendering scenes: on this computer, or on any other one that has Blender and can be reached with ssh.

A scene is packed into one .blend with everything in it, so the other computer needs nothing but Blender.
Computers are listed in targets.toml (see targets.example.toml) and picked with --on NAME."""

import shlex
import shutil
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from engine.project import ROOT

from . import blender


@dataclass(frozen=True)
class Quality:
    size: tuple
    samples: int


QUALITY = {
    "still": Quality((720, 1280), 16),
    "draft": Quality((720, 1280), 8),
    "final": Quality((1080, 1920), 16),
    "cover": Quality((1080, 1920), 32),
}
# for a computer without a graphics card: slower and a little different, good enough to see what is where
CPU = """
s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = 6; c.use_denoising = True
c.use_adaptive_sampling = False; c.max_bounces = 4; c.volume_bounces = 0; c.transparent_max_bounces = 48
c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 1
s.render.resolution_x, s.render.resolution_y = 360, 640
"""


def settings(kind, cpu=False):
    q = QUALITY[kind]
    text = "import bpy; s = bpy.context.scene\n"
    text += f"s.render.resolution_x, s.render.resolution_y = {q.size}; s.eevee.taa_render_samples = {q.samples}\n"
    return text + (CPU if cpu else "")


def arguments(scene, out, kind, frames, cpu):
    """What Blender is told. frames: numbers, or None for the whole shot."""
    what = ["-f", ",".join(map(str, frames))] if frames else ["-a"]
    return ["-b", str(scene), "--python-expr", settings(kind, cpu), "-o", f"{out}/f_####", *what]


@dataclass
class Here:
    """This computer."""

    jobs: int = 1
    cpu: bool = False
    name: str = "this computer"

    def render(self, scene, out, kind, frames, log):
        with log.open("w") as f:
            subprocess.run([*blender.local(), *arguments(scene, out, kind, frames, self.cpu)], stdout=f, stderr=f)


@dataclass
class There:
    """Another computer: the scene goes there with rsync, the pictures come back."""

    name: str
    host: str
    blender: str = "blender"
    folder: str = "town-render"
    jobs: int = 1
    cpu: bool = False
    ssh: list = field(default_factory=lambda: ["ssh", "-o", "ServerAliveInterval=20", "-o", "ConnectTimeout=15"])

    def _ssh(self, command, **options):
        return subprocess.run([*self.ssh, self.host, command], **options)

    def _copy(self, source, target):
        subprocess.run(["rsync", "-a", "--partial", "-e", shlex.join(self.ssh), source, target], check=True)

    def render(self, scene, out, kind, frames, log):
        job = f"{self.folder}/{kind}_{scene.stem}"
        self._ssh(f"mkdir -p {job} && rm -rf {job}/frames && mkdir {job}/frames", check=True)
        self._copy(str(scene), f"{self.host}:{job}/scene.blend")
        command = [*shlex.split(self.blender), *arguments("scene.blend", "$PWD/frames", kind, frames, self.cpu)]
        line = " ".join(shlex.quote(c).replace("$PWD", "'\"$PWD\"'") for c in command)
        with log.open("w") as f:
            self._ssh(f"cd {job} && {line}", stdout=f, stderr=f)
        self._copy(f"{self.host}:{job}/frames/", f"{out}/")
        self._ssh(f"rm -rf {job}")

    def check(self):
        """Can we get in, and is there a Blender?"""
        done = self._ssh(f"{self.blender} --version", capture_output=True, text=True)
        return (
            done.stdout.splitlines()[0] if done.returncode == 0 and done.stdout else done.stderr.strip() or "no answer"
        )


def targets():
    path = ROOT / "targets.toml"
    return tomllib.loads(path.read_text()) if path.exists() else {}


def target(name=None, jobs=None, cpu=False):
    if not name:
        return Here(jobs or 1, cpu)
    known = targets()
    if name not in known:
        raise SystemExit(
            f"{name!r} is not in targets.toml. There is: {', '.join(known) or 'nothing yet, copy targets.example.toml'}"
        )
    t = There(name, **known[name])
    t.jobs, t.cpu = jobs or t.jobs, cpu or t.cpu
    return t


def render(film, shot, key, kind, where, frames=None):
    """Render one built scene to out/<kind>/<shot>. Skips what is there already for the same scene (`key`)."""
    out = film.out / kind / shot["id"]
    first = shot.get("off", 0)
    wanted = frames or range(first + 1, first + shot["end"] - shot["start"] + 1)
    note = out / "scene.key"
    stamp = f"{key} {'cpu' if where.cpu else 'gpu'}"
    have = lambda: all((out / f"f_{f:04d}.jpg").exists() for f in wanted)
    if note.exists() and note.read_text() == stamp and have():
        return out
    if not (note.exists() and note.read_text() == stamp):
        shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    note.write_text(stamp)
    log = film.out / "logs" / f"{kind}_{shot['id']}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    print(f"  rendering {shot['id']} ({len(list(wanted))} pictures) on {where.name}", flush=True)
    where.render(Path(film.out / "scenes" / f"{shot['id']}.blend"), out, kind, frames, log)
    if not have():
        tail = "\n    ".join(log.read_text(errors="replace").strip().splitlines()[-12:])
        raise SystemExit(f"{shot['id']} was not rendered:\n    {tail}\n  everything: {log}")
    return out
