"""From the ledge: the men from the table step into the wall, it is whole again; like a wave from the rock to the sea, three hundred bronze shields turn round and look up at the guns."""

from math import pi

import numpy as np
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth

s.mark_f(1, (-43, 5, 68), (-1, 20, 1), 27)
s.mark_f(s.n, (-38, 6, 56), (-2, 20, 1), 27)
narrows(s, "seven", clear=[(-24, 24, -60, 70)], near=None, focus=(60, 40), look=dict(exposure=0.18))
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(2)
X, Y = ROWS(20, 15)
late = np.arange(300) >= 140
t0 = 18 + (X + 21) * 0.42 + r.uniform(-1.4, 1.4, 300)
a0 = np.where(late, r.uniform(9, 16, 300), 0)
run_ = late & (f < a0)
Yf = Y + np.where(late, 0.38 * np.maximum(0, a0 - f), 0)
u = smooth((f - t0) / 9)
w = Herd(s, "Spartan", X, Yf, 0.0 - pi / 2 * u, "wall")
w.mode[:] = np.where(run_, "march", np.where(f < t0 + 4, "wall", "up"))
w.put(hero=0, flag=lambda i: i // 20 in (5, 11) and i % 20 in (3, 10, 16))
