"""Straight down on the line where they meet: twenty against twenty, everybody behind can only wait. Then down to their eyes."""

from math import pi

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.common import N_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd

A = 46
s.mark_f(1, (-1, -9.4, 74), (0, -3.6, 0), 29)
s.mark_f(A, (-1, -7.8, 56), (0, -3.6, 0), 29)
s.mark_f(s.n, (17.5, -9.6, 11.0), (-3, -2.2, 1.8), 27)
narrows(s, "day", clear=[(-26, 26, -120, 70)], fine=[(-24, 24, -20, 14, 0.5)], focus=(40, 0))
f = F(s)
X, Y = ROWS(20, 15)
r = np.random.default_rng(2)
L = Herd(s, "Spartan", X, Y, 0.0, "wall", phase0=r.uniform(0, 1, 300))
M = L.mode
for i in range(20):
    for a in range(2 + 3 * int(r.integers(0, 6)), s.n, 26 + int(r.integers(0, 12))):
        M[a : a + 18, i] = "thrust"
        L.phase[a : a + 18, i] = np.linspace(0, 0.99, 18)[: len(M[a : a + 18, i])]
L.Y[:, :20] += 0.25 * np.sin(f * 0.3 + np.arange(20) * 1.7)
X, Y = ROWS(18, 26, (0, -5.6), pi, 2.5, 3.3, 0.25)
R = Herd(s, "Roman", X, Y, N_, "stand")
k = np.arange(18)
push = np.maximum(0, np.sin(f * 0.24 + k * 2.1)) * 1.1
R.Y[:, :18] += push - 0.5
R.mode[:, :18] = np.where(push > 0.55, "charge", "stand")
R.phase[:, :18] = f * 0.07 + k * 0.3
R.Y[:, 18:] += 0.16 * np.sin(f * 0.12 + np.arange(R.m - 18) * 0.9)
for n_, (i, f0) in enumerate(((4, 12), (11, 24), (7, 38), (15, 52), (9, 62))):
    R.fling(i, f0, (r.uniform(-0.08, 0.08), -0.16, 0.42), (-0.12, 0.03), 0.05, floor=0.0)
    R.hide(i, f0 + 16)
L.put(hero=26, flag=lambda i: i // 20 in (5, 11) and i % 20 in (3, 10, 16))
R.put(hero=26, flag=lambda i: i // 18 in (6, 14, 22) and i % 18 in (3, 9, 14))
s.dust(lambda f: [(x, -3.6, 0.6) for x in range(-18, 19, 6)] if f % 7 == 1 else [], 2.2, density=0.35)
