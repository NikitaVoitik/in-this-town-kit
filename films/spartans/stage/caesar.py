"""Caesar against the three hundred."""

from math import sin

import numpy as np

from engine.anim import key
from films.spartans.stage.common import fr
from films.spartans.stage.ground import ground

F = lambda s: np.arange(1, s.n + 2, dtype=float)[:, None]


def half(y):
    return np.interp(
        y, [-330, -230, -150, -100, -80, 200], [66, 60, 42, 26, 19.0, 19.0]
    )  # half the width of the ground at y


def legion_flags(i):
    return i % 97 == 13


def gladius_up(s, a, f0=1, f1=8):
    s.hold(s.gladius(), a, "Right", rot=(135, 0, 0))
    s.gesture(
        a,
        (0, -40, 0, 0),
        (fr(s, f0) if f0 > 1 else 0.001, -40, 0, 0),
        (fr(s, f1), -150, -20, 0),
        (1, -154, -24, 0),
        bone="RightUpperArm",
    )


def runner(s, a, path, step=8.5, name="run"):
    """Moves an actor along path(f) -> (x, y, yaw) and bobs him a little."""
    for f in range(1, s.n + 2):
        x, y, w = path(f)
        key(a.mark, f, location=(x, y, ground(x, y) + 0.28 * abs(sin(f * 0.55))), rotation_euler=(0, 0, w))
