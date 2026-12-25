"""Q32: the shore in the sun (T41) turns into the storm (T42). The dark comes down out of the sky, crosses the sea
and reaches us, without a cut. Run by pipeline/make.py with parts, out, frames and length."""

import cv2
import numpy as np

START, STOP = 5, 25  # frames in which the dark comes down

day, storm = parts
h, w = cv2.imread(str(day / f"f_{frames[0]:04d}.jpg")).shape[:2]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ragged():
    """Cloudy noise, twice the size of the picture, for the edge of the dark."""
    rng, out = np.random.default_rng(4), np.zeros((h * 2, w * 2), np.float32)
    for size, amount in ((w / 3.2, 1.0), (w / 8, 0.5), (w / 20, 0.22)):
        n = rng.normal(size=(h * 2 // 8, w * 2 // 8)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), size / 8, sigmaY=size / 14)
        out += cv2.resize(n / n.std(), (w * 2, h * 2), interpolation=cv2.INTER_CUBIC) * amount
    return out / out.std()


noise = ragged()
down = np.arange(h, dtype=np.float32)[:, None] / h
for f in frames:
    a, b = (cv2.imread(str(p / f"f_{f:04d}.jpg")).astype(np.float32) for p in parts)
    u = (f - START) / (STOP - START)
    if u <= 0:
        picture = a
    elif u >= 1:
        picture = b
    else:
        x, y = int(w * 0.5 * u), int(h * 0.18 * (1 - u) + 10)
        front = -0.30 + 1.75 * u**1.15  # where the edge of the dark stands, 0 top .. 1 bottom
        dark = smooth((front - down - 0.10 * noise[y : y + h, x : x + w]) / 0.42 + 0.5)[..., None]
        ahead = smooth(u * 1.6)  # the day is already going grey in front of it
        grey = a.mean(2, keepdims=True)
        a = (a + (grey - a) * 0.35 * ahead) * (1 - 0.30 * ahead)
        picture = a * (1 - dark) + b * dark
    cv2.imwrite(str(out / f"f_{f:04d}.jpg"), np.clip(picture, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
