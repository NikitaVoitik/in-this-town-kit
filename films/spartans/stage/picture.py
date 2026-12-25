"""The painting shot, Q49: sizes, camera and timing that its two scenes and the blend have in common. Plain Python."""

import math

U = 0.0125  # studs of one pixel of the real painting
WIDTH, HEIGHT = 960 * U, 1126 * U
LENS = 85
FAR = 71.0  # from the camera to the horse, once we have pulled back
WALL = 5.6  # how far behind the horse the canvas hangs
PAINT = (21, 34)  # frames in which it is painted
FRAME = (28, 40)  # frames in which the frame closes around it


def soft(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def camera(f):
    """-> distance, to the right, up"""
    u = soft((f - 23) / 21)
    return 38 + (69 - 38) * u - 0.07 * max(0, f - 44), 0.55 * (1 - u), 0.30 * (1 - u) - 3.0 * u


def frame_size(f):
    """The frame comes from behind us, closes round the picture and sits."""
    a, b = FRAME
    t = (f - a) / (b - a)
    if t <= 0:
        return 2.3
    if t < 1:
        return 1 + 1.3 * (1 - t) ** 1.7
    return 1 - 0.012 * math.exp(-(f - b) / 2.2) * math.cos((f - b) * 1.5) if f < b + 12 else 1.0
