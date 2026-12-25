"""The sound of a film: voices, effects and a song on the timeline of its shots.

films/<film>/sound.py is run with `m`, the Mixer:

    m.hit(m.at("Q05", 7), "cannon_near", -4)                a sound at frame 7 of Q05, 4 dB down
    m.bed(m.at("Q07"), m.end("Q11"), "sea", -17)            a sound laid end to end under several shots
    m.flow([(3.0, -40), (4.0, -12), (9.0, -40)], "storm")   a long sound that swells and sinks
    m.song("song.mp3", [Section(0, 9, -10), ...])           parts of a song, louder where nobody talks
    m.duck({"Q34": 17})                                     push the effects of a shot further under the voice

Sounds come from films/<film>/sounds and assets/sounds; `town sounds` lists them. Those of library/sounds.toml are
silent until you have made them (`town sounds FILM --fill`). Without a sound.py a film has its voices only."""

import runpy
import subprocess
import tempfile
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

from engine.project import ASSETS, FPS, ROOT
from engine.timeline import plain

from .audio import RATE, add, band, count, db, edge, limit, loudness, read, rms, speed, write

LOUDNESS = -14  # what TikTok, YouTube and Instagram play at
KINDS = (".flac", ".wav", ".mp3", ".ogg")
MADE = ASSETS / "made/sounds"  # what ElevenLabs has made for you
RECIPES = tomllib.loads((ROOT / "library/sounds.toml").read_text())


@dataclass
class Section:
    """A part of the song: from `start` to `stop` in the film, played from `place` in the song.

    With `meets`, `place` is the moment of the song that falls on that time of the film (a drop on a cut)."""

    start: float
    stop: float
    level: float  # dB against the voice
    place: float = 0.0
    meets: float | None = None
    lift: float = 3.0  # dB louder where nobody talks
    dull: float = 0  # Hz: play it muffled, as from next door
    stop_dead: bool = False  # cut it off hard, with a short echo
    rise: float = 0.012
    fall: float = 0.012


def folders(film):
    return [film.folder / "sounds", film.assets / "sounds", ASSETS / "sounds", MADE]


def available(film):
    return sorted({p.stem for d in folders(film) if d.exists() for p in d.iterdir() if p.suffix in KINDS})


class Mixer:
    def __init__(self, film):
        self.film = film
        self.cut = film.cut
        self.shots = {s["id"]: s for s in self.cut}
        self.length = self.cut[-1]["end"] / FPS
        self.size = round(self.length * RATE)
        voice = read(film.voice, 1)[: self.size] if film.has("voice.wav") else np.zeros(0, "f")
        self.voice = self._even(np.pad(voice, (0, self.size - len(voice))))
        self.effects = np.zeros((count(self.length), 2), "f")
        self.music = np.zeros((self.size + 3 * RATE, 2))
        self.ducks = {}
        self.silent = set()  # sounds nobody has made yet
        self.sound = lru_cache(None)(self._sound)

    # ---- time
    def at(self, shot, frame=1):
        """Seconds in the film of a frame of a shot, counted like in its scene."""
        s = self.shots[shot]
        return (s["start"] + frame - 1 - (s.get("off", 0) if frame != 1 else 0)) / FPS

    def end(self, shot):
        return self.shots[shot]["end"] / FPS

    def time(self, text):
        """A time written like in shots.toml: "iam. + 0.02" """
        return self.film.clock(text)

    def word(self, shot, word, side="start"):
        return next(c[side] for c in self.shots[shot]["cues"] if plain(c["word"]) == word)

    # ---- effects
    def _sound(self, name):
        for d in folders(self.film):
            for kind in KINDS:
                if (d / (name + kind)).exists():
                    return read(d / (name + kind))
        if name in RECIPES:
            self.silent.add(name)
            return np.zeros((count(RECIPES[name]["seconds"]), 2), "f")
        raise SystemExit(f"There is no sound {name!r}. There is: {', '.join(available(self.film))}")

    def hit(self, at, name, level=0.0, side=0.0, pitch=1.0, length=None, skip=0.0, fade=None):
        """One sound. level in dB, side -1 left .. 1 right, pitch 0.5 = half as fast and an octave down."""
        x = speed(self.sound(name), pitch)[count(skip) :]
        if length:
            x = edge(x[: count(length)], fade or 0.0006, fade or min(0.09, length * 0.19))
        add(self.effects, at, x, db(level), side)

    def bed(self, start, stop, name, level, fade=0.25, skip=0.0, side=0.0, dull=0):
        """A sound that lies under a stretch of the film."""
        x = self.sound(name)[count(skip) :]
        n = count(stop - start)
        x = edge(np.concatenate([x] * (1 + n // max(1, len(x))))[:n].copy(), fade, fade)
        add(self.effects, start, band(x, 0, dull), db(level), side)

    def flow(self, points, name, skip=0.0, side=0.0, dull=0):
        """A long sound that swells and sinks. points: (second, dB), with straight lines in between."""
        start, stop = points[0][0], points[-1][0]
        x = self.sound(name)[count(skip) :]
        n, seam = count(stop - start), count(0.35)
        if len(x) >= n:
            y = x[:n].copy()
        else:  # laid end to end with a soft seam
            y, i = np.zeros((n + len(x), 2), "f"), 0
            ramp = np.sqrt(np.linspace(0, 1, seam)[:, None])
            while i < n:
                piece = x.copy()
                if i:
                    piece[:seam] *= ramp
                piece[-seam:] *= ramp[::-1]
                y[i : i + len(piece)] += piece[: len(y) - i]
                i += len(piece) - seam
            y = y[:n]
        level = np.interp(np.arange(n) / RATE + start, *zip(*points))
        add(self.effects, start, edge(band(y, 0, dull) * db(level)[:, None].astype("f"), 0.02, 0.05), 1.0, side)

    def swish(self, at, level=-17, pitch=1.0, side=0.0):
        """The camera whips round: loudest exactly on the cut."""
        self.hit(at - 0.19 / pitch, "cut_swish", level, side, pitch)

    def duck(self, extra):
        """{shot: dB}: how much further its effects go down while somebody talks."""
        self.ducks.update(extra)

    # ---- the voice
    def _even(self, voice):
        """Small words at the start of a line ("The", "He") drown first: lift a word much quieter than its line."""
        gain = np.zeros(self.size, "f")
        for shot in self.cut:
            words = [w for w in shot["cues"] if not w.get("speaker")]
            level = []
            for w in words:
                a = int(w["start"] * RATE)
                level.append(20 * np.log10(np.sqrt((voice[a : max(int(w["end"] * RATE), a + 480)] ** 2).mean()) + 1e-6))
            for w, r in zip(words, level):
                a, b = max(0, int((w["start"] - 0.03) * RATE)), int((w["end"] + 0.02) * RATE)
                gain[a:b] = np.clip(np.median(level) - 2 - r, 0, 6)
        gain = gaussian_filter1d(gain, 0.012 * RATE)
        return np.clip(voice * 10 ** (gain / 20), -0.95, 0.95).astype("f")

    def _make_room(self):
        """While somebody talks the effects go down, most of all in the band of the voice."""
        voice = self.voice
        loud = np.sqrt((np.pad(voice, (0, -len(voice) % 480)).reshape(-1, 480) ** 2).mean(1))
        talk = np.clip((20 * np.log10(maximum_filter1d(loud, 14) + 1e-7) + 48) / 22, 0, 1)
        talk = gaussian_filter1d(talk, 4.7)
        talk = np.interp(np.arange(self.size) / 480, np.arange(len(talk)) + 0.5, talk).astype("f")
        fx = np.pad(self.effects, ((0, max(0, self.size - len(self.effects))), (0, 0)))[: self.size]
        middle = butter(2, [890, 4930], btype="bandpass", fs=RATE, output="sos")
        for j in (0, 1):
            fx[:, j] -= 0.39 * sosfiltfilt(middle, fx[:, j]).astype("f") * talk
        extra = np.zeros(self.size, "f")
        for shot, amount in self.ducks.items():
            extra[count(self.at(shot)) : count(self.end(shot))] = amount
        fx *= db(-(3.2 + gaussian_filter1d(extra, 1500)) * talk)[:, None]
        return limit(fx, -3)

    # ---- the song
    def song(self, file, sections):
        """Lay parts of a song under the film (see Section). Its level follows the loudness of the voice."""
        if not self.film.has(file):
            print(f"  {file} is not here: the film has no music")
            return
        voice = self.voice
        talks = np.abs(voice) > 0.02
        high = lambda z: sosfilt(butter(4, 150, "high", fs=RATE, output="sos"), z, axis=0)
        reference = rms(high(voice)[talks]) if talks.any() else 0.12
        w = int(0.35 * RATE)
        speech = (fftconvolve(talks.astype(float), np.ones(w), mode="same") > w * 0.02).astype(float)
        k = np.hanning(int(0.2 * RATE))
        speech = np.clip(fftconvolve(speech, k / k.sum(), mode="same"), 0, 1)
        path = self.film.file(file)
        song = sosfilt(butter(2, 34, "high", fs=RATE, output="sos"), read(path).astype(float), axis=0)
        song_high = high(song)
        hall = _hall()
        bus = self.music
        for s in sections:
            stop = min(s.stop, self.length)
            place = s.place if s.meets is None else s.place - (s.meets - s.start)
            n, i, q = int((stop - s.start) * RATE), int(s.start * RATE), int(place * RATE)
            x = song[q : q + n].copy() if q >= 0 else song[:0]
            if len(x) != n:
                raise SystemExit(
                    f"The song is not long enough: {s} needs {place:.1f} to {place + n / RATE:.1f} s, it has {len(song) / RATE:.1f} s"
                )
            level = reference / rms(song_high[q : q + n]) * db(s.level)
            if s.dull:
                x = sosfilt(butter(3, s.dull, "low", fs=RATE, output="sos"), x, axis=0)
            e = speech[i : i + n]
            x[: len(e)] *= (level * db(s.lift * (1 - e)))[:, None]
            f = int(s.rise * RATE)
            x[:f] *= np.sin(np.linspace(0, np.pi / 2, f))[:, None]
            f = int((max(s.fall, 0.09) if s.stop_dead else s.fall) * RATE)
            x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
            bus[i : i + n] += x
            if s.stop_dead:
                y = x[-int(0.45 * RATE) :]
                echo = np.stack([fftconvolve(high(y)[:, j], hall[:, j]) for j in (0, 1)], 1) * 0.17
                a = i + n - len(y)
                echo = echo[: min(len(echo), len(bus) - a)]
                bus[a : a + len(echo)] += echo

    # ---- the end
    def mix(self, path):
        """Everything together, at the loudness the platforms want. Returns (loudness, peak)."""
        self.fx = self._make_room()
        total = self.fx + self.voice[:, None] + self.music[: self.size]
        if not np.abs(total).max():
            write(path, total)
            return -99.0, -99.0
        gain = 0.0
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "mix.wav"
            for _ in range(4):
                x = (total * db(gain)).astype("f")
                write_limited(raw, path, x)
                level, peak = loudness(path)
                if abs(level - LOUDNESS) < 0.15:
                    break
                gain += LOUDNESS - level
        return level, peak

    def report(self):
        """How far the voice stands above the rest in every shot (dB, 150 Hz to 6 kHz). Below 5 it is hard to understand."""
        middle = butter(3, [150, 6000], btype="bandpass", fs=RATE, output="sos")
        voice = sosfilt(middle, self.voice)
        rest = sosfilt(middle, (self.fx + self.music[: self.size]).mean(1))
        talks = np.abs(self.voice) > 0.02
        out = {}
        for s in self.cut:
            if not s["cues"]:
                continue
            a, b = int(s["cues"][0]["start"] * RATE), min(self.size, int(s["cues"][-1]["end"] * RATE))
            u = talks[a:b]
            if u.sum() >= 2000:
                out[s["id"]] = round(float(20 * np.log10(rms(voice[a:b][u]) / rms(rest[a:b][u]))), 1)
        return out


def write_limited(raw, path, x):
    write(raw, x, loud=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(raw)]
        + [
            "-af",
            "alimiter=limit=0.82:attack=4:release=60:level=disabled",
            "-ar",
            str(RATE),
            "-c:a",
            "pcm_s24le",
            str(path),
        ],
        check=True,
    )


def _hall():
    """The echo of a big room, made from noise."""
    rate, rng = 44100, np.random.default_rng(1)
    t = np.arange(int(1.6 * rate)) / rate
    x = np.stack([rng.normal(size=len(t)) * np.exp(-t / 0.38) for _ in (0, 1)], 1)
    x = sosfilt(butter(2, [250, 5000], "band", fs=rate, output="sos"), x, axis=0)
    x[: int(0.02 * rate)] = 0
    return x / np.sqrt((x**2).sum(0))


def arrange(film):
    m = Mixer(film)
    script = film.folder / "sound.py"
    if script.exists():
        runpy.run_path(str(script), init_globals={"m": m, "Section": Section})
    return m


def fill(film):
    """Make the sounds of library/sounds.toml that this film uses and that are not there yet."""
    from . import elevenlabs

    todo = sorted(arrange(film).silent)
    print(f"{len(todo)} sounds to make, {sum(RECIPES[k]['seconds'] for k in todo):.0f} seconds together")
    MADE.mkdir(parents=True, exist_ok=True)
    for name in todo:
        print(f"  {name}: {RECIPES[name]['text']}", flush=True)
        (MADE / f"{name}.mp3").write_bytes(elevenlabs.effect(**RECIPES[name]))


def make(film, path=None):
    """Mix the sound of a film to out/sound.wav."""
    path = path or film.out / "sound.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    m = arrange(film)
    level, peak = m.mix(path)
    print(f"sound: {path}, {m.length:.1f} s, {level} LUFS, peak {peak} dB")
    if m.silent:
        print(f"  {len(m.silent)} sounds are not made yet and stay silent: town sounds {film.name} --fill")
    low = {k: v for k, v in m.report().items() if v < 5}
    if low:
        print("  the voice is hard to hear in", ", ".join(f"{k} ({v} dB)" for k, v in low.items()))
    return path
