"""The film we are working on: its folder, its settings, its shots. Plain Python, no Blender.

from engine.project import film, asset
film().shots["Q05"]          one shot, with its frames and words (engine/timeline.py)
film().file("faces/x.png")   a file of the film, from its folder or from its downloaded assets
asset("models/cast.blend")   a file of the shared library
"""

import json
import os
import tomllib
from functools import cached_property, lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(os.environ.get("TOWN_ASSETS", ROOT / "assets")).resolve()
FONT = ROOT / "engine/fonts/Montserrat.ttf"
FONT_BOLD = ROOT / "engine/fonts/Montserrat-ExtraBold.ttf"
FPS = 24
USED = set()  # every file a scene was made from; engine/build.py writes them down


class Film:
    def __init__(self, name):
        self.name = name
        self.folder = ROOT / "films" / name
        if not (self.folder / "film.toml").exists():
            raise SystemExit(f"No film called {name!r}: films/{name}/film.toml is missing")
        self.assets = ASSETS / "films" / name
        self.out = Path(os.environ.get("TOWN_OUT", self.folder / "out"))

    @cached_property
    def settings(self):
        return tomllib.loads((self.folder / "film.toml").read_text())

    @cached_property
    def shots(self):
        from . import timeline

        return {s["id"]: s for s in timeline.load(self)}

    @cached_property
    def words(self):
        """Every spoken word with its time, made by `town voices`."""
        return json.loads(self.file("words.json").read_text()) if self.has("words.json") else []

    @cached_property
    def clock(self):
        from . import timeline

        return timeline.Clock(self.words)

    @property
    def cut(self):
        """The shots that are in the film, in order. Extra scenes (`extra = true`) are left out."""
        return [s for s in self.shots.values() if not s.get("extra")]

    @property
    def voice(self):
        return self.file("voice.wav")

    def file(self, name):
        for folder in (self.folder, self.assets):
            if (folder / name).exists():
                USED.add(folder / name)
                return folder / name
        raise FileNotFoundError(f"{name} is neither in films/{self.name} nor in the downloaded assets of this film")

    def has(self, name):
        return (self.folder / name).exists() or (self.assets / name).exists()

    def script(self, shot):
        """The script that builds a shot: its own, or the one it names (`script = "place"`) to share it with others."""
        return self.folder / "shots" / f"{self.shots[shot].get('script', shot)}.py"


@lru_cache
def _film(name):
    return Film(name)


def film(name=None):
    """The film by name, or the current one ($TOWN_FILM, set by the `town` command)."""
    name = name or os.environ.get("TOWN_FILM")
    if not name:
        raise SystemExit("Which film? Set TOWN_FILM or use the `town` command")
    return _film(name)


def asset(name):
    path = ASSETS / name
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: run `town assets pull`")
    USED.add(path)
    return path
