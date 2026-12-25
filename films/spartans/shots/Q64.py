"""Behind the rocks at the road, row after row, the bearskins come up. The eagle last."""

from math import pi

import numpy as np
from films.spartans.stage.camp import flat
from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth

s.mark_f(1, (-15.5, -80.5, 2.6), (-24.5, -102, 4.0), 28)
s.mark_f(20, (-15.0, -80.8, 2.8), (-24.4, -102, 4.4), 28)
s.mark_f(s.n, (-12.6, -80.0, 9.0), (-24, -106, 5.0), 28)
narrows(
    s,
    "seven",
    clear=[(-46, 40, -150, -74)],
    fine=[(-44, -2, -112, -74, 0.45)],
    near=(-20, -96, 18),
    look=dict(sunway=(-0.70, -0.45, -0.36), exposure=0.12),
)
flat(
    s,
    [
        (-37, -96, 7, 4.2),
        (-31, -95.5, 6, 3.4),
        (-25.5, -96.4, 7, 3.6),
        (-19.6, -96, 6, 3.2),
        (-14.6, -97, 5, 3.0),
        (-8.6, -98, 5, 3.0),
    ],
    seed=5,
)
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(3)
X, Y = ROWS(12, 12, (-24, -101), 0, 3.2, 4.0, 0.12)
Y = 2 * -101 - Y
row = np.arange(len(X)) // 12
G = Herd(s, "Guard", X, Y, N_, "stand")
G.size[:, (X > -9.6) | np.array([ground(x, y) > 1.6 for x, y in zip(X, Y)])] = 0
t0 = 15 + row * 2.2 + r.uniform(0, 3.0, len(X))
u = np.clip((f - t0) / 9, 0, 1)
FL = np.isin(np.arange(len(X)), (29, 74, 81))
t0 = np.where(FL, 27 + 5 * row / 6, t0)
u = np.where(FL, np.clip((f - t0) / 15, 0, 1), np.clip((f - t0) / 9, 0, 1))
v = smooth(u)
G.pitch[:] = np.where(FL, -1.46, 1.46) * (1 - v)
G.lift[:] = (
    0.6 * (1 - v)
    - 1.1 * np.sin(np.clip(u, 0, 1) * pi) * np.where(FL, 0, 1)
    + 0.12 * np.sin(np.clip((f - t0 - 9) / 6, 0, 1) * pi)
)
G.put(hero=60, flag=lambda i: i in (29, 74, 81))
s.motes(40, (-40, -4, -112, -84, 2, 12), (-0.05, 0.02, 0.02), 0.06, color=(1, 0.66, 0.30), seed=4, power=1.6)
s.spot((-24, -100, 5), (12, 14, 5), (1, 0.80, 0.56), 2600, 6)
