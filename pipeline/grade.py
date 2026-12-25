"""The colours of the finished picture: glow around bright things, darker corners, a little contrast and colour.

A film picks one in film.toml (grade = "war"), a shot can have its own in shots.toml: a name, or some of the
numbers below, like { glow = 0.2, hi = [0.02, 0.0, -0.02] }."""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageFilter

GRADES = {
    "plain": dict(contrast=0.036, color=1.07, glow=0.28, glow_from=0.72, corners=1.0, lo=(0, 0, 0), hi=(0, 0, 0)),
    "war": dict(
        contrast=0.062,
        color=1.20,
        glow=0.42,
        glow_from=0.66,
        corners=1.9,
        lo=(-0.012, -0.004, 0.022),  # tint of the shadows
        hi=(0.018, 0.004, -0.020),  # tint of the bright parts
    ),
}


def pick(film, shot):
    base = film.settings.get("grade", "plain")
    own = shot.get("grade", base)
    return GRADES[own] if isinstance(own, str) else {**GRADES[base], **own}


@lru_cache(2)
def _corners(size):
    w, h = size
    y, x = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
    return (1 - 0.13 * np.clip((x * x * 0.7 + y * y * 0.75) - 0.35, 0, 1))[..., None].astype(np.float32)


def grade(im, g):
    w, h = im.size
    small = np.asarray(im.resize((w // 6, h // 6), Image.BILINEAR), np.float32) / 255
    bright = np.clip(np.clip(small - g["glow_from"], 0, 1) * 2.2, 0, 1)
    bright = Image.fromarray((bright * 255).astype(np.uint8))
    blur = lambda part: (
        np.asarray(bright.filter(ImageFilter.GaussianBlur(w / 6 / part)).resize((w, h), Image.BILINEAR), np.float32)
        / 255
    )
    glow = blur(45)
    if g["glow"] > 0.3:  # strong glow also gets a wide, soft part
        glow = glow * 0.6 + blur(14) * 0.7
    a = np.asarray(im, np.float32) / 255
    a = 1 - (1 - a) * (1 - np.clip(glow * g["glow"], 0, 1))
    a = a * (1 - (1 - _corners((w, h))) * g["corners"])
    a = a - g["contrast"] * np.sin(2 * np.pi * a)
    light = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    a = light + (a - light) * g["color"]
    a = a + (1 - light) ** 2 * np.array(g["lo"], np.float32) + light**2 * np.array(g["hi"], np.float32)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
