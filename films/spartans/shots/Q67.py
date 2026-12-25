"""From above: the hit side breaks, and the whole block swings its shields round to the road. The other side stands open to the mountain now."""

from math import pi

import numpy as np
from films.spartans.stage.common import N_, W_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth
from library.armies.volley import volley

s.mark_f(1, (-6, -30, 74), (-1, 10, 0), 27)
s.mark_f(s.n, (-8, -24, 70), (-1, 12, 0), 27)
narrows(s, "seven", clear=[(-24, 24, -80, 70)], near=None, focus=(60, 20), look=dict(exposure=0.18))
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(2)
X, Y = ROWS(20, 15, jitter=0.14)
t0 = 3 + Y * 0.22 + r.uniform(-1, 1.5, 300)
u = smooth((f - t0) / 8)
w = Herd(s, "Spartan", X, Y, W_ * (1 - u), "up")
w.mode[:] = np.where(f < t0 + 4, "up", "wall")
for i in range(80):
    if r.random() < (0.72, 0.45, 0.22, 0.08)[i // 20]:
        w.loose[:, i] = True
        w.pitch[:, i] = (1 if i % 3 else -1) * pi / 2
        w.lift[:, i] = -0.75
        w.yaw[:, i] = r.uniform(-3, 3)
        w.Y[:, i] += r.uniform(0, 2.6)
for i in range(80, 160):
    if r.random() < (0.40, 0.28, 0.16, 0.08)[i // 20 - 4]:
        w.fling(
            i,
            (13 if i % 2 else 35) + int(r.integers(0, 5)),
            (r.uniform(-0.05, 0.05), r.uniform(0.20, 0.42), r.uniform(0.28, 0.50)),
            spin=(r.uniform(0.10, 0.18), r.uniform(-0.06, 0.06)),
            floor=0.2,
        )
w.put(hero=0, flag=lambda i: i // 20 in (5, 11) and i % 20 in (3, 10, 16))
X, Y = ROWS(13, 9, (-1, -21), 0, 3.1, 3.7, 0.08)
Y = 2 * -21 - Y
G = Herd(s, "Guard", X, Y, N_, "aim")
G.put(hero=0, flag=lambda i: i in (45, 71))
volley(s, [(x, y, N_) for x, y in zip(X[:39], Y[:39])], 10, puffs=2, smoke=0.7)
volley(s, [(x, y, N_) for x, y in zip(X[:39], Y[:39])], 32, puffs=1, smoke=0.6, seed=5)
