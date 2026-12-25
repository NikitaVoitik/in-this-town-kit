"""Straight down. Nobody turns, nobody runs: the balls from the mountain tear lanes through the block, the Guard comes up from the road, halts and fires. Every Spartan falls where he stands, with his face to the enemy. One is left in the middle: Leonidas."""

import random
from math import hypot, pi

import numpy as np
from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from library.armies.volley import volley
from library.people.greeks.kings import arms, leonidas

H1, V1, V2 = 24, 30, 43
s.mark_f(1, (-1, -14, 84), (-1, 8, 0), 27)
s.mark_f(20, (-1, -13, 81), (-1, 8, 0), 27)
s.mark_f(56, (-0.3, -13.5, 46), (-0.1, 0.2, 0), 27)
s.mark_f(s.n, (-0.3, -13.5, 42), (-0.1, -0.6, 0), 27)
narrows(s, "seven", clear=[(-24, 24, -80, 70)], near=None, focus=(60, 20), look=dict(exposure=0.18))
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(6)
q = random.Random(4)
X, Y = ROWS(20, 15, jitter=0.16)
w = Herd(s, "Spartan", X, Y, 0.0, "wall")
gone = {9, 10}
D = {}
[w.hide(i, 1) for i in gone]


def lie(i):
    w.loose[:, i] = True
    w.pitch[:, i] = (1 if i % 3 else -1) * pi / 2
    w.lift[:, i] = -0.75
    w.yaw[:, i] = r.uniform(-3, 3)
    w.Y[:, i] += r.uniform(0, 2.6)
    gone.add(i)


for i in range(120):
    if i not in gone and r.random() < (0.72, 0.45, 0.30, 0.22, 0.20, 0.14)[i // 20] and hypot(X[i], Y[i]) > 7.5:
        lie(i)


def fall(i, t, vx, vy, vz):
    """He is hit on frame t and lies flat when he lands; never on top of Leonidas, never on the rocks."""
    a, b, c = q.uniform(*vx), q.uniform(*vy), q.uniform(*vz)
    T = next(j for j in range(2, 90) if c * j - 0.0225 * j * j < -0.6)
    if X[i] + a * T > 20.5:
        a = (20.5 - X[i]) / T
    if X[i] + a * T < -21:
        a = (-21 - X[i]) / T
    x1, y1 = X[i] + a * T, Y[i] + b * T
    d = hypot(x1, y1)
    R = q.uniform(7.0, 9.5)
    if d < 7:
        k = hypot(X[i], Y[i]) + 1e-6
        u, v = X[i] / k, Y[i] / k + 0.15
        m = hypot(u, v)
        a, b = (
            (u / m * R - X[i]) / T,
            (v / m * R - Y[i]) / T,
        )  # thrown aside: there is an empty ring round him at the end
    w.fling(i, int(t), (a, b, c), spin=(q.choice((1, -1)) * pi / 2 / T, 0), floor=-0.6)
    on = np.clip(np.arange(s.n + 1) - (int(t) - 1), 0, T) / T
    w.yaw[:, i] += on * q.uniform(0.5, 2.8) * q.choice((1, -1))
    gone.add(i)


for t, y0, a in (
    (3, 14, 0.10),
    (6, 32, -0.08),
    (9, 22, 0.05),
    (12, 40, -0.10),
    (15, 9, 0.12),
    (18, 28, -0.05),
    (22, 36, 0.04),
    (26, 18, 0.08),
    (33, 44, -0.06),
    (37, 25, 0.05),
):
    for i in range(300):
        dx = X[i] + 22
        if i not in gone and abs(Y[i] - y0 - a * dx) < 1.75:
            fall(i, t + dx * 0.16, (0.16, 0.46), (-0.16, 0.16), (0.34, 0.58))
    for j in range(8):
        D.setdefault(int(t + j * 0.85), []).append((-21 + j * 5.6, y0 + a * j * 5.6, 1.6))
for i in range(300):
    if i in gone:
        continue
    row = i // 20
    t = (
        V1 + 2 + row * 0.5 + q.uniform(0, 3)
        if q.random() < (0.7 if row < 7 else 0.3)
        else V2 + 2 + row * 0.15 + q.uniform(0, 3)
    )
    fall(i, t, (-0.10, 0.14), (0.10, 0.34), (0.20, 0.34))
w.put(hero=0, flag=lambda i: i // 20 in (5, 11) and i % 20 in (3, 16))
a = leonidas(s, (0, 0, ground(0, 0)), 0.0, "fierce", wind=0.5)
arms(s, a, right=(-1.9, -0.5, 1.4), left=(1.42, -0.92, 0.9))
x, y = ROWS(13, 12, (-1, -21), 0, 3.1, 3.7, 0.08)
y = 2 * -21 - y
go = 5.0 * np.clip((f - 1) / (H1 - 1), 0, 1)
G = Herd(s, "Guard", x, y + go, N_, "level")
G.mode[:] = np.where(f < H1, "level", "aim")
G.put(hero=0, flag=lambda i: i in (45, 97, 71))
volley(s, [(p, o + 5, N_) for p, o in zip(x[:39], y[:39])], V1, puffs=2, smoke=0.55)
volley(s, [(p, o + 5, N_) for p, o in zip(x[:39], y[:39])], V2, puffs=1, smoke=0.5, seed=5)
s.spot((0, 0, 5), (3, -5, 16), (1, 0.80, 0.55), 2600, 5)
s.dust(
    lambda f: D.get(f, []), 4.2, density=0.8, rise=0.05, drift=(0.10, 0), color=(0.92, 0.78, 0.62), life=24, grow=2.0
)
s.shake(2, 46, 0.4)
