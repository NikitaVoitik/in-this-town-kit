"""script.toml -> voice.wav and words.json (every word with its time).

Each line of the script becomes one recording in films/<film>/voice:

    [[line]]
    id = "leo"                       the name the shots use
    who = "narrator"                 a voice of film.toml; left out = narrator
    text = "Then Leo sent Xerxes."   what the captions show
    say = "[worried] Then Leo..."    only if it is spoken differently (moods in brackets, how a name sounds)
    gap = 0.4                        silence after it, in seconds
    volume = 1.2                     louder or softer than the others
    audio = "me.wav"                 your own recording from films/<film>/voice, instead of a made one

Without an ElevenLabs key a line gets a mumble of the right length. Everything works with it: timing, lips,
captions. Lines are only made again when their text or voice changes."""

import hashlib
import json
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path

import numpy as np

from engine.timeline import plain

from . import elevenlabs
from .audio import RATE, band, count, edge, read, rms, write

LEVEL = 0.17  # loudness of every line


def script(film):
    lines = tomllib.loads((film.folder / "script.toml").read_text())["line"]
    ids = [x["id"] for x in lines]
    if len(set(ids)) < len(ids):
        raise SystemExit(
            "two lines of the script have the same id: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1}))
        )
    return lines


def words_of(text, letters, starts, ends):
    """Group the times of the letters into words. What is in [brackets] is a mood, not a word."""
    spoken = "".join(letters)
    spoken = re.sub(r"\[[^\]]*\]", lambda m: " " * len(m[0]), spoken)
    times = [(starts[m.start()], ends[m.end() - 1]) for m in re.finditer(r"\S+", spoken) if re.search(r"\w", m[0])]
    shown = text.split()
    if len(times) == len(shown):
        return [(w, a, b) for w, (a, b) in zip(shown, times)]
    return spread(shown, times[0][0], times[-1][1]) if times else spread(shown, 0, 1)


def spread(shown, start, stop):
    """No times known: every word gets room by its length."""
    size = [len(w) + 2 for w in shown]
    out, t = [], start
    for w, s in zip(shown, size):
        d = s / sum(size) * (stop - start)
        out.append((w, t, t + d * 0.92))
        t += d
    return out


def mumble(shown, who):
    """A placeholder: one soft hum for each syllable, higher or lower for each speaker."""
    base = 105 + int(hashlib.sha1(who.encode()).hexdigest(), 16) % 90
    parts, words, t = [], [], 0.0
    for i, w in enumerate(shown):
        syllables = max(1, len(re.findall(r"[aeiouy]+", w.lower())))
        start = t
        for k in range(syllables):
            d = 0.15 + 0.02 * min(4, len(w) / syllables)
            z = np.arange(count(d)) / RATE
            tone = base * (1.08 - 0.12 * i / max(1, len(shown)) + 0.03 * (k % 2)) * (1 - 0.15 * z / d)
            wave = sum(np.sin(2 * np.pi * h * np.cumsum(tone) / RATE) / h for h in range(1, 12))
            parts.append(edge(band(wave.astype("f"), 180, 1500) * np.sin(np.pi * z / d) ** 0.5, 0.01, 0.03))
            t += len(parts[-1]) / RATE
        words.append((w, start, t))
        pause = 0.26 if w[-1] in ".?!" else 0.14 if w[-1] in ",:;" else 0.03
        parts.append(np.zeros(count(pause), "f"))
        t += pause
    return np.concatenate(parts), words


def recording(film, name, shown):
    """Your own sound file. The words are spread over it by their length, which is good enough for most lines.

    For better lips and captions put the times beside it, NAME.json: {"line": [start, end], "words": [[start, end], ...]}
    in seconds. Such a recording counts as finished: it is not trimmed, and stays as loud as it is."""
    path = film.file(f"voice/{name}")
    note = path.with_suffix(".json")
    if not note.exists():
        x = level(trim(read(path, 1))[0])
        return x, spread(shown, 0.03, len(x) / RATE - 0.1), (0, len(x) / RATE)
    d = json.loads(note.read_text())
    if len(d["words"]) != len(shown):
        raise SystemExit(f"{note} has times for {len(d['words'])} words, the line in script.toml has {len(shown)}")
    x = read(path, 1)
    return x, [(w, a, b) for w, (a, b) in zip(shown, d["words"])], d.get("line", (0, len(x) / RATE))


def spoken_by_machine(film, line, voice):
    """The line in an ElevenLabs voice. Kept in films/<film>/voice, asked for again only when something changes."""
    folder = film.folder / "voice"
    folder.mkdir(exist_ok=True)
    say = line.get("say", line["text"])
    stamp = hashlib.sha1(json.dumps([say, voice, line.get("take", 1)], sort_keys=True).encode()).hexdigest()[:10]
    note, sound = folder / f"{line['id']}.json", folder / f"{line['id']}.mp3"
    if not (note.exists() and sound.exists() and json.loads(note.read_text())["stamp"] == stamp):
        print(f"  speaking {line['id']}: {say}")
        seed = {"seed": line["take"]} if "take" in line else {}
        mp3, letters, starts, ends = elevenlabs.speak(say, {**voice, **seed})
        sound.write_bytes(mp3)
        note.write_text(json.dumps({"stamp": stamp, "letters": letters, "starts": starts, "ends": ends}))
    d = json.loads(note.read_text())
    pitch, tempo = voice.get("pitch", 1.0), voice.get("speed", 1.0)
    x = read(sound, 1) if pitch == tempo == 1 else bend(sound, pitch, tempo)
    k = pitch * tempo
    x, cut = trim(x)
    times = words_of(line["text"], d["letters"], [t / k for t in d["starts"]], [t / k for t in d["ends"]])
    return x, [(w, max(0, a - cut), max(0.03, b - cut)) for w, a, b in times]


def bend(path, pitch, tempo):
    """Higher and faster like a record (pitch), then slower or faster without changing the pitch (tempo)."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "x.wav"
        chain = f"aresample={RATE},asetrate={RATE * pitch},aresample={RATE},atempo={tempo}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-af", chain, str(out)], check=True)
        return read(out, 1)


def trim(x):
    """Cut the silence off both ends. Returns the sound and how many seconds went at the start."""
    h = RATE // 200
    level = 20 * np.log10(np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
    loud = np.where(level > level.max() - 30)[0]
    a = max(0, loud[0] - 6) * h
    return edge(x[a : (loud[-1] + 20) * h], 0.004, 0.02), a / RATE


def make(film):
    """Record what is new, put all lines in a row, write voice.wav and words.json."""
    voices, lines = film.settings.get("voices", {}), script(film)
    t = film.settings.get("start", 0.0)
    sounds, words, made_up = [], [], set()
    for line in lines:
        who, shown = line.get("who", "narrator"), line["text"].split()
        if "audio" in line:
            x, spoken, span = recording(film, line["audio"], shown)
        else:
            if voices.get(who, {}).get("id") and elevenlabs.key():
                x, spoken = spoken_by_machine(film, line, voices[who])
            else:
                x, spoken = mumble(shown, who)
                made_up.add(who)
            x, span = level(x), (0, len(x) / RATE)
        begin = max(0, t - span[0])  # a breath before the first word may lie over the end of the line before
        sounds.append((begin, soften(x * line.get("volume", 1.0))))
        speaker = {} if who == "narrator" else {"speaker": who}
        row = [
            {"word": w, "start": round(begin + a, 3), "end": round(begin + b, 3), "at": line["id"], **speaker}
            for w, a, b in spoken
        ]
        stop = t + span[1] - span[0]
        row[0]["line_start"], row[-1]["line_end"] = round(t, 3), round(stop, 3)
        words += row
        t = stop + line.get("gap", 0.25)
    track = np.zeros(count(t + 1) + max(len(x) for _, x in sounds), "f")
    for at, x in sounds:
        track[count(at) : count(at) + len(x)] += x
    write(film.folder / "voice.wav", track[: count(t)])
    (film.folder / "words.json").write_text(
        "[\n" + ",\n".join(json.dumps(w, ensure_ascii=False) for w in words) + "\n]\n"
    )
    print(f"voices: {len(lines)} lines, {t:.1f} s")
    if made_up:
        why = "no voice id in film.toml" if elevenlabs.key() else "no ElevenLabs key"
        print(f"  placeholder sounds for {', '.join(sorted(made_up))} ({why})")


def level(x):
    """Every line equally loud, whatever it was recorded with."""
    return x * LEVEL / rms(x[np.abs(x) > 0.02 * np.abs(x).max()])


def soften(x):
    """Round off peaks instead of cutting them."""
    return x if np.abs(x).max() < 0.95 else np.tanh(x)


def find(film, word):
    """Where a word is said: for writing `at` in shots.toml."""
    return [(w["at"], w["start"]) for w in film.words if plain(w["word"]).lower() == word.lower()]
