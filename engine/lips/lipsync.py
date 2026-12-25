"""Plan discrete visemes using speech energy and optional word timing. Only bake() needs Blender."""

import json
import math
import re
import subprocess
import wave
from pathlib import Path

import numpy as np


def decode(path):
    try:
        with wave.open(str(path), "rb") as wav:
            w = wav.getsampwidth()
            if w not in (1, 2, 4):
                raise wave.Error("Use ffmpeg for 24-bit PCM")
            samples = np.frombuffer(wav.readframes(wav.getnframes()), {1: "u1", 2: "<i2", 4: "<i4"}[w])
            mono = samples.reshape((-1, wav.getnchannels())).mean(axis=1)
            return (mono - int(w == 1) * 128) / (1 << (8 * w - 1)), wav.getframerate()
    except (wave.Error, EOFError):
        data = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
        )
        return np.frombuffer(data, dtype="<f4"), 16000


def letters(word):
    word = re.sub("[^a-z]", "", word.lower())
    if word.endswith("e") and len(word) > 3:
        word = word[:-1]
    result = []
    for group in re.findall("ph|oo|ou|ow|oa|ee|ea|[a-z]", word):
        if group in ("m", "b", "p"):
            v = "mbp"
        elif group in ("ph", "f", "v"):
            v = "fv"
        elif group in ("oo", "ou", "ow", "oa", "o", "u", "w"):
            v = "o"
        elif group in ("ee", "ea", "i", "e", "y"):
            v = "wide"
        elif group == "a":
            v = "open"
        else:
            v = "slight"
        if not result or result[-1] != v:
            result.append(v)
    return result or ["slight"]


def holds(raw):
    """Minimum-cost segmentation into holds of at least two frames. Silence is a hard boundary."""
    if len(raw) < 2:
        raise ValueError("Allow two or more frames for a cue")
    # Any hold of length >=2 is a sum of twos and threes. Store the cheapest prefix ending at i.
    best = [0] + [float("inf")] * len(raw)
    back = [None] * (len(raw) + 1)
    for i in range(2, len(raw) + 1):
        for size in (2, 3):
            j = i - size
            if j < 0 or not math.isfinite(best[j]):
                continue
            block = raw[j:i]
            shape = "closed" if "closed" in block else max(block, key=block.count)
            loss = best[j] + sum(v != shape for v in block)
            if loss < best[i]:
                best[i] = loss
                back[i] = (j, shape)
    i = len(raw)
    runs = []
    while i:
        i, v = back[i]
        runs.append((i, v))
    keys = []
    for i, v in reversed(runs):
        if not keys or keys[-1][1] != v:
            keys.append((i, v))
    return keys


def plan(audio, words=None, *, start=1, end=None, fps=24, speaker=None, offset=0):
    """Audio offset in seconds. End inclusive. Untimed audio uses energy alone."""
    x, sr = decode(audio)
    if fps <= 0 or offset < 0:
        raise ValueError("Expected positive fps and nonnegative audio offset")
    if end is None:
        end = start + math.ceil((len(x) / sr - offset) * fps) - 1
    n = end - start + 1
    if n < 2:
        raise ValueError("Expected at least two frames")
    if isinstance(words, (str, Path)):
        words = json.loads(Path(words).read_text())
    if speaker is not None:
        if words is None or not any(w.get("speaker") == speaker for w in words):
            raise ValueError("Expected timed words with this speaker label")
        words = [w for w in words if w.get("speaker") == speaker]
    if words is not None:
        words = sorted(words, key=lambda w: w["start"])
    energy = []
    for i in range(n):
        a, b = [round((offset + k / fps) * sr) for k in (i, i + 1)]
        part = x[a:b]
        energy.append(float(np.sqrt(np.mean(part * part))) if len(part) else 0)
    peak = max(0.00001, float(np.percentile(energy, 96)), 0.3 * max(energy))
    noise = min(0.36 * peak, float(np.percentile(energy, 15)))
    gate = max(0.0006, peak * 0.039, noise * (0.83 if words is not None else 1.65))
    raw = []
    j = 0
    for i, rms in enumerate(energy):
        t = offset + (i + 0.5) / fps
        level = rms / peak
        shape = "closed"
        if words is not None:
            while j < len(words) and words[j]["end"] <= t:
                j += 1
            if j < len(words) and words[j]["start"] <= t:
                word = words[j]
                choices = word.get("shapes") or letters(word["word"])
                frac = (t - word["start"]) / (word["end"] - word["start"])
                v = choices[min(len(choices) - 1, int(frac * len(choices)))]
                if rms >= gate or (v in ("mbp", "fv") and rms > 0.0006):
                    shape = "slight" if v in ("open", "wide") and level < 0.23 else v
        elif rms >= gate:
            shape = "wide" if level > 0.81 else "open" if level > 0.47 else "slight"
        raw.append(shape)
    return [(start + i, v) for i, v in holds(raw)], end


def bake(actor, audio, words=None, *, start=1, end=None, fps=None, speaker=None, offset=0):
    """Replace Mouth keys inside the range only. The existing face track remains independent."""
    import bpy

    from .mouths import SHAPES, key, material, stepped

    scene = bpy.context.scene
    fps = fps or scene.render.fps / scene.render.fps_base
    keys, end = plan(audio, words, start=start, end=end, fps=fps, speaker=speaker, offset=offset)
    indices = [(frame, SHAPES.index(v)) for frame, v in keys]
    m = material(actor)
    socket = m.node_tree.nodes["Mouth"].outputs[0]
    key(socket, indices[0][1], start)
    fc = stepped(m, socket)
    points = fc.keyframe_points
    for i in reversed(range(len(points))):
        if start < points[i].co.x <= end:
            points.remove(points[i], fast=True)
    fc.update()
    for f, index in indices[1:]:
        key(socket, index, f)
    stepped(m, socket)
    scene.frame_set(scene.frame_current)
    return keys
