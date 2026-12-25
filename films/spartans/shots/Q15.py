"""One ball comes back. It stops at his boot."""

import math
from math import sin

from engine.anim import key, linear, object_in
from films.spartans.stage.common import N_, ball, blur, fr, nap
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from mathutils import Vector as V

s.mark_f(1, (-10.4, -127.4, 5.6), (-13.6, -135.0, 4.7), 33)
s.mark_f(s.n, (-10.6, -127.8, 5.4), (-13.6, -135.0, 4.6), 34)
narrows(
    s,
    "day",
    parts=("land", "plants", "rocks", "sea"),
    clear=[(-24, 6, -134, -110)],
    look=dict(sunway=(-0.45, -0.55, -0.62)),
)
X, Y = -14.2, -135.6
n = nap(s, X, Y, N_ - 0.30)
s.gesture(n, (0, 0, 0, 0), (fr(s, 9), 0, 0, 0), (fr(s, 16), 26, 0, 6), (1, 28, 0, 6))
b = object_in("The ball", ball(0.5))
r_ = 0.5
E = V((X + 0.85, Y + 1.55, 0))
d = V((0.62, 0.78, 0)).normalized()
STOP = 12
dist = lambda f: (
    9.0 * (max(0, 1 - (f - 1) / (STOP - 1))) ** 1.7
    + (0.10 * sin((f - STOP) * 0.7) * math.exp(-(f - STOP) * 0.25) if f > STOP else 0)
)
for f in range(1, s.n + 2):
    p = E + d * dist(f)
    key(b, f, location=(p.x, p.y, ground(p.x, p.y) + r_ * 0.94), rotation_euler=(dist(f) / r_, 0, -0.67))
linear(b)
s.dust(
    lambda f: (
        [tuple(E + d * dist(f) + V((0, 0, ground(E.x, E.y) + 0.3)))]
        if f < STOP and f % 2
        else [(E.x, E.y, ground(E.x, E.y) + 1.3)]
        if f % 4 == 0
        else []
    ),
    0.5,
    density=0.45,
    color=(0.85, 0.78, 0.70),
    rise=0.05,
    life=16,
)
s.troops(
    "French",
    420,
    (-6, -158, 0),
    26,
    N_,
    "stand",
    spacing=(4.0, 4.4),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
s.spot((X, Y, 5), (4, 6, 2), (1, 0.84, 0.66), 300, 3)
blur(s, 2.4)
