"""Five o'clock. A rout: his men run for their lives, bent, without muskets, some fall, the colours go down, balls throw up earth and men. Behind them the slope is white with Austrians under yellow flags with the black eagle. One man does not move."""

import random
from math import hypot

import numpy as np
from films.spartans.stage.common import N_, blur, fr
from films.spartans.stage.marengo import AU, dropped, fall, plain, village
from library.armies.herd import ROWS, Herd
from library.effects.gunfire import clods
from library.effects.smoke import Smoke
from mathutils import Vector as V

X, Y = 1.0, 0.0
s.mark_f(1, (5.2, -15.5, 5.2), (0.4, 14, 9.0), 27)
s.mark_f(s.n, (3.6, -11.2, 5.0), (0.6, 14, 8.2), 29)
plain(s, "powder", exposure=0.25)
n = s.actor("Napoleon", (X, Y, s.z(X, Y)), N_ + 0.22)
s.gesture(n, (0, -2, 0, 0), (fr(s, 30), -3, 0, 0), (fr(s, 40), 0, 0, 26), (1, 0, 0, 24))
village(s, [(-46, 58, 0.35, 0), (-66, 74, 0.5, 3), (52, 62, -0.35, 2)], k=1.5)
f = np.arange(1, s.n + 2, dtype=float)[:, None]
r = np.random.default_rng(4)
# the rout: bent double, muskets thrown away, some hold their hats, some have their hands over their heads
m = 300
c = r.integers(0, 26, m)
cx, cy = r.uniform(-34, 36, 26), r.uniform(-6, 78, 26)
x0 = np.where(r.random(m) < 0.55, cx[c] + r.normal(0, 2.6, m), r.uniform(-36, 38, m))
y0 = np.where(r.random(m) < 0.55, cy[c] + r.normal(0, 3.4, m), r.uniform(-6, 80, m))
v = r.uniform(0.44, 0.86, m)
d = x0 - X
lane = 4.4 * np.sign(d + 0.01) * np.exp(-((d / 5.0) ** 2))
wob = r.uniform(0.3, 1.4, m)
x = x0 + lane + wob * np.sin(f * r.uniform(0.05, 0.11, m) + x0)
y = y0 - v * f
cam = np.interp(f[:, 0], (1, s.n), (5.2, 3.6))[:, None]
near = np.exp(-(((x - cam) / 4.0) ** 2)) * 1 / (1 + np.exp((y + 6) / 1.2))
x = x + near * 5.6 * np.sign(x - cam + 0.01)
HITS = ((4, -10, 20), (13, 12, 27), (22, -8, 12), (32, 13, 17), (41, -14, 24), (50, 8, 22))
kind = r.integers(0, 10, m)
down = {}
for i in range(m):
    for t, a, b in HITS:
        q_ = hypot(x[t - 1, i] - a, y[t - 1, i] - b)
        if q_ < 4.6 and i not in down:
            down[i] = (
                t + int(q_ / 3),
                (0.34 * (x[t - 1, i] - a) / (q_ + 0.5), 0.34 * (y[t - 1, i] - b) / (q_ + 0.5), r.uniform(0.42, 0.70)),
            )
    if i not in down and r.random() < 0.20:
        down[i] = (int(r.integers(5, s.n - 6)), (r.uniform(-0.05, 0.05), -r.uniform(0.30, 0.55), r.uniform(0.16, 0.30)))
for nm, ks in (("hat", (0, 1, 2, 3)), ("bare", (4, 5, 6, 7)), ("panic", (8, 9))):
    I = [i for i in range(m) if kind[i] in ks]
    R = Herd(s, "French flee " + nm, x[:, I], y[:, I], None, "run", seed=5)
    for k, i in enumerate(I):
        if i in down:
            fall(R, k, *down[i], side=r.uniform(-0.4, 0.4))
    R.put(hero=34, z=s.z)
# three colours go down
fx, fy = np.array([-7.5, 10.0, -14.0]), np.array([24.0, 34.0, 40.0])
FL = Herd(s, "French", fx + 0 * f, fy - 0.55 * f, None, "charge", seed=2)
for k, t in enumerate((12, 30, 44)):
    fall(FL, k, t, (0.03, -0.40, 0.22), side=(0.5, -0.5, 0.4)[k])
FL.put(hero=60, flag=lambda i: True, z=s.z)
dropped(s, 74, (-22, 24, -11, 34), [(-1.5, 3.5, -2, 2.5), (2.6, 7, -16, -8)])
# the white slope
for cx, y1, k, w in ((-33, 70, 12, 17), (30, 72, 12, 17), (0, 98, 14, 20), (-62, 112, 10, 16), (62, 114, 10, 16)):
    A, B = ROWS(w, k, (cx, y1), 0, 3.4, 4.0, 0.15, seed=w)
    H = AU(s, np.broadcast_to(A, (s.n + 1, len(A))), B - 0.36 * f, 0.0, "march")
    H.put(hero=0, flag=lambda i, w=w: i // w in (0, 4, 8) and i % w in (2, 7, 12), z=s.z)
A, B = ROWS(26, 3, (0, 46), 0, 2.7, 3.2, 0.1)
H = AU(s, np.broadcast_to(A, (s.n + 1, len(A))), B - 0.36 * f, 0.0, "march")
H.put(hero=0, flag=lambda i: i in (3, 9, 16, 22), z=s.z)
S = Smoke(s, lit=(1.0, 0.82, 0.62), dark=(0.46, 0.34, 0.42), power=1.05)
S.bank([(q * 9 - 44, 36 + (q % 3) * 7, s.z(q * 9 - 44, 40) + 2.0) for q in range(11)], 5.0, 0.5)
D = {}
q = random.Random(2)
for t, a, b in HITS:
    clods(s, V((a, b, s.z(a, b))), t, 26, power=1.35, size=0.34, seed=t, life=26, up=(0.3, 0.8))
    D[t] = [(a, b, 1.2)] * 2
    D[t + 1] = [(a, b, 3.4)]
    D[t + 2] = [(a, b, 5.6)]
S.done()
s.dust(lambda f: D.get(f, []), 3.4, density=0.8, rise=0.07, color=(0.62, 0.46, 0.36), life=34, grow=2.0)
s.dust(
    lambda f: [(q.uniform(-22, 24), q.uniform(-4, 34), 0.5)] if f % 2 else [],
    2.6,
    density=0.28,
    color=(1.2, 0.86, 0.60),
)
s.spot((X, Y, 5), (-3, 9, 2), (1, 0.80, 0.56), 420, 4)
s.motes(50, (-16, 16, -10, 20, 1, 14), (-0.05, -0.05, 0.04), 0.06, color=(1, 0.42, 0.10), seed=5, power=2.2)
s.shake(3, s.n, 0.16)
blur(s, 2.8)
