"""Q49: our mountain (T44, mirrored) is painted over, stroke by stroke, into David's picture in its gold frame (T45).
Horse and camera are the same in both scenes, so only the world changes. Run by pipeline/make.py."""

import math

import cv2
import numpy as np
from films.spartans.stage.picture import FAR, HEIGHT, LENS, PAINT, WALL, WIDTH, camera, frame_size, soft

mountain, painting = parts
h, w = cv2.imread(str(mountain / f"f_{frames[0]:04d}.jpg")).shape[:2]
k = h / 1280
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:h, 0:w].astype(np.float32)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def grain(across, along):
    n = cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), across * k, sigmaY=along * k)
    return n / n.std()


def strokes():
    """When the brush passes over each pixel, 0..1: broad slanted strokes, one after the other, from both sides."""
    a = math.radians(-24)
    along = X * math.cos(a) + Y * math.sin(a)
    along = (along - along.min()) / (along.max() - along.min())
    across = -X * math.sin(a) + Y * math.cos(a)
    across -= across.min()
    wobble = cv2.resize(rng.normal(size=(9, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 9 * k
    stroke = ((across + wobble) / (118 * k)).astype(int)
    count = stroke.max() + 1
    order = np.argsort(np.argsort(np.arange(count) + rng.normal(0, 1.7, count))) / (count - 1)
    side = rng.integers(0, 2, count)
    bristles = rng.normal(size=(1, int(across.max()) + 50)).astype(np.float32)
    bristles = cv2.GaussianBlur(bristles, (0, 0), 1.6 * k)[0]
    bristles /= bristles.std()
    when = 0.56 * (1 - order[stroke]) + 0.36 * np.where(side[stroke] == 1, along, 1 - along)
    when += 0.035 * bristles[(across + wobble).astype(int).clip(0, len(bristles) - 1)] + 0.04
    return (when - when.min()) / (when.max() - when.min())


when = strokes()
ragged = 0.30 * grain(26, 4) + 0.22 * grain(5, 22)  # the paint ends in dabs, not in a line
weave = (np.sin(X / k * 1.55) * 0.5 + np.sin(Y / k * 1.55) * 0.5)[..., None] * 1.6
dabs = grain(1.2, 4)[..., None] * 2.0


def box(half_wide, half_high, depth, cam, edge=0):
    """1 inside an upright rectangle of the scene that stands `depth` behind the horse, 0 outside, as the camera sees it."""
    distance, x, z = cam
    scale = h * LENS / 36 / (distance + depth)
    left, right = w / 2 + (-half_wide - x) * scale, w / 2 + (half_wide - x) * scale
    top, bottom = h / 2 - (half_high - z) * scale, h / 2 - (-half_high - z) * scale
    inside = np.minimum(np.minimum(X - left, right - X), np.minimum(Y - top, bottom - Y))
    return smooth((inside + ragged * edge) / edge + 0.5) if edge else (inside > 0).astype(np.float32)


def oil(x):
    flat = cv2.edgePreservingFilter(np.clip(x, 0, 255).astype(np.uint8), flags=1, sigma_s=16 * k, sigma_r=0.22)
    return flat.astype(np.float32) * 0.8 + x * 0.2 + weave + dabs


for f in frames:
    a = cv2.imread(str(mountain / f"f_{f:04d}.jpg"))[:, ::-1].astype(np.float32)
    u = (f - PAINT[0]) / (PAINT[1] - PAINT[0])
    if u > 0:
        b = cv2.imread(str(painting / f"f_{f:04d}.jpg")).astype(np.float32)
        cam, size = camera(f), frame_size(f)
        half = [side / 2 * (FAR + WALL) / FAR * 1.10 for side in (WIDTH, HEIGHT)]
        grown = 2.6 * soft((f - 33) / 5)
        canvas = np.minimum(
            box(half[0] - 0.35 + grown, half[1] - 0.35 + grown, WALL, cam, 34 * k), box(*half, WALL, cam)
        )[..., None]
        done = smooth((u * 1.12 - when) / 0.07)[..., None]
        wet = np.exp(-(((u * 1.12 - when - 0.05) / 0.035) ** 2))[..., None] * (
            u < 1
        )  # the edge of a fresh stroke shines
        painted = (oil(a) if u < 1.9 else a) * (1 - canvas) + oil(b) * canvas
        a = a * (1 - done) + painted * done + wet * 26
        if size < 2.2:  # the frame closes around it
            hole = box(WIDTH / 2 * size, HEIGHT / 2 * size, 0, cam)[..., None]
            a = a * hole + b * (1 - hole)
    cv2.imwrite(str(out / f"f_{f:04d}.jpg"), np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
