"""He does to them what they did to Caesar: the whole army turns its back, all at once, he turns his horse and gallops after them, away from us."""

from math import pi

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.common import N_, way
from films.spartans.stage.hat import appear
from films.spartans.stage.road import narrows
from library.armies import cavalry
from library.armies.herd import ROWS, Herd, smooth
from mathutils import Vector as V

s.mark_f(1, (12.5, -79.5, 9.6), (0.2, -104, 6.6), 30)
s.mark_f(20, (12.0, -79.8, 10.4), (0.8, -106, 6.0), 30)
s.mark_f(s.n, (11.6, -81.0, 11.4), (2.6, -112, 5.0), 31)
narrows(s, "day", clear=[(-46, 40, -230, -70)], near=(0, -96, 26), look=dict(sunway=(-0.50, -0.50, -0.62)))
f = np.arange(1, s.n + 2, dtype=float)[:, None]
r = np.random.default_rng(4)
X, Y = ROWS(17, 26, (0, -110), 0, 4.0, 4.5, 0.5)
Y = 2 * -110 - Y
row = np.arange(len(X)) // 17
a0 = 6 + np.minimum(row, 12) * 0.45 + r.uniform(-1, 1.4, len(X))
u = smooth((f - a0) / 9)
t = np.maximum(0, f - a0 - 8)
go = np.where(t < 6, t * t / 12, t - 3) * r.uniform(0.54, 0.66, len(X))
A = N_ + r.uniform(-0.04, 0.04, len(X)) + np.where(r.uniform(0, 1, len(X)) < 0.8, 1, -1) * pi * u
H = Herd(s, "French", X, Y - go, A, None, still="stand")
H.mode[:] = np.where(t > 0, "charge", "stand")
H.put(hero=36, flag=lambda i: i // 17 % 5 == 2 and i % 17 in (3, 8, 13))
T1, T2 = 8, 21
P, D, B = [V((2.2, -96.0, 0))], [0], []
for q in range(1, s.n + 3):
    t = max(0, min(1, (q - T1) / (T2 + 3 - T1)))
    a = N_ - pi * 0.97 * t * t * (3 - 2 * t)
    B.append(a)
    v = 0 if q < T1 else 0.16 + 0.56 * max(0, min(1, (q - T2 + 3) / 9))
    P.append(P[-1] + way(a) * v)
    D.append(D[-1] + v)
for mode, f0, f1 in (("walk", 1, T2), ("gallop", T2 + 1, None)):
    n = s.actor("Napoleon", (0, 0, 0))
    h = s.actor("Hero", (0, 0, 0), mood="neutral")
    m = cavalry.ride(s, n, h, mode, yaw=N_, peek=1, phase=lambda f, k=cavalry.TRAVEL[mode]: D[int(f) - 1] / k)
    for q in range(1, s.n + 2):
        key(m.root, q, location=P[q - 1], rotation_euler=(0, 0, B[q - 1]))
    linear(m.root)
    appear(s, m.root, f0, f1)
s.spot((3, -97, 8), (4, 9, 2), (1, 0.84, 0.66), 700, 4)
s.dust(
    lambda f: [(x, -112 - (f % 5) * 8, 0.4) for x in range(-30, 31, 10)] if f > 18 and f % 5 == 0 else [],
    2.6,
    density=0.35,
)
s.dust(lambda f: [tuple(P[f - 1] + V((0, 1.5, 0.3)))] if f > T2 and f % 3 == 0 else [], 1.8, density=0.4)
