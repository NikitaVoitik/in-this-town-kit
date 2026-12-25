"""Small tools for sound: load, filter, fade, change speed, limit. All sound here is 48 kHz stereo, as float arrays (n, 2)."""

import re
import subprocess

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

RATE = 48000


def read(path, channels=2):
    """Any sound file, through ffmpeg."""
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(RATE), "-ac", str(channels), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(command, check=True, capture_output=True).stdout, np.float32).copy()
    return x.reshape(-1, 2) if channels == 2 else x


def write(path, x, loud=False):
    """loud: keep values above 1 (for a file that still goes through a limiter)."""
    x = np.asarray(x, np.float32)
    channels = 1 if x.ndim == 1 else x.shape[1]
    command = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", str(channels), "-i", "-"]
    kind = ["-c:a", "pcm_f32le" if loud else "pcm_s24le"] if str(path).endswith(".wav") else []
    subprocess.run([*command, *kind, str(path)], input=x.tobytes(), check=True)


def count(seconds):
    return round(seconds * RATE)


def db(x):
    """Decibels to a factor."""
    return 10 ** (np.asarray(x) * 0.05)


def rms(x):
    return np.sqrt(np.mean(x**2) + 1e-12)


def edge(x, rise=0.002, fall=0.04):
    """Fade in and out."""
    y = x.copy()
    for seconds, part in ((rise, y), (fall, y[::-1])):
        k = min(count(seconds), len(x))
        if k:
            part[:k] *= np.linspace(0, 1, k).reshape((-1,) + (1,) * (y.ndim - 1))
    return y


def band(x, low=0, high=0, order=2):
    """Keep what lies between two frequencies; 0 = open on that side."""
    if not low and not high:
        return x
    kind = "bandpass" if low and high else "highpass" if low else "lowpass"
    limits = [low, high] if low and high else low or high
    return sosfilt(butter(order, limits, kind, fs=RATE, output="sos"), x, axis=0).astype("f")


def speed(x, factor):
    """Faster and higher, or slower and deeper, like a record."""
    if abs(factor - 1) < 1e-6:
        return x
    if factor > 1.045:
        x = band(x, 0, 22200 / factor, 5)
    a, b = np.arange(0, len(x) - 1, factor), np.arange(len(x))
    return np.column_stack([np.interp(a, b, y) for y in x.T]).astype("f")


def add(track, at, x, gain=1.0, side=0.0):
    """Lay a sound on a track at a time. side: -1 left .. 1 right."""
    i = count(at)
    if i < 0:
        x, i = x[-i:], 0
    if i >= len(track) or len(x) == 0:
        return
    x = x[: len(track) - i]
    track[i : i + len(x)] += x * (gain * np.sqrt(np.array([[1 - side, 1 + side]])))


def limit(x, ceiling):
    """Hold the loudest moments under a ceiling (dB) without a click."""
    loud = maximum_filter1d(np.abs(x).max(1), count(0.016))
    gain = np.minimum(1, db(ceiling) / (loud + 1e-8))
    gain = 1 + fftconvolve(gain - 1, np.hanning(481) / 240, mode="same")
    return x * gain[:, None]


def loudness(path):
    """(loudness in LUFS, highest peak in dB) of a file."""
    text = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True
    ).stderr.split("Summary")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+)", text)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", text)[1])
