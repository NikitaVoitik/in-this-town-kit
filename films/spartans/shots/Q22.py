"""They turn round and run, straight at us, the red wall behind them."""

from math import pi

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.common import N_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd

s.mark_f(1, (6.5, 52, 7.0), (-1, 8, 4.0), 32)
s.mark_f(s.n, (7.5, 62, 7.6), (-1, 18, 4.0), 32)
narrows(
    s,
    "day",
    clear=[(-26, 26, -60, 110)],
    fine=[(-24, 24, 6, 60, 0.5)],
    focus=(50, 40),
    look=dict(sunway=(-0.72, -0.14, -0.52)),
)
f = F(s)
r = np.random.default_rng(5)
X, Y = ROWS(20, 11, (0, 6), 0, 2.2, 3.2, 0.2)
t0 = 2 + 9 * (1 - Y / Y.max()) * 0.8 + r.uniform(0, 4, len(X))
t0 = np.where(Y > 25, t0 * 0.6, t0)
run = np.maximum(0, f - t0 - 9)
v = r.uniform(0.60, 0.74, len(X))
yy = Y + v * np.minimum(run, 3) ** 2 / 6 + v * np.maximum(0, run - 3)
L = Herd(s, "Spartan", X * (1 - 0.0 * f), yy, 0.0, "run")
L.mode[:] = np.where(f < t0 - 2, "wall", np.where(run <= 0, "turn", "run"))
L.yaw = np.where(L.mode == "run", N_, 0.0) + 0 * L.yaw
ph = np.clip(1 - (f - t0 + 2) / 11, 0, 0.99)
L.phase = np.where(L.mode == "turn", ph, L.phase)
L.X += (L.mode == "run") * 0
L.put(hero=34, flag=None)
fx, fy = ROWS(17, 1, (0, -2.6), pi, 2.45)
p = f * 0.20
T1 = Herd(s, "Turtle front", fx, np.tile(fy, (s.n + 1, 1)) + p, N_, "march", phase0=0.0)
fx, fy = ROWS(17, 12, (0, -5.6), pi, 2.45, 2.75)
T2 = Herd(s, "Turtle", fx, np.tile(fy, (s.n + 1, 1)) + p, N_, "march", phase0=0.0)
T1.put(hero=0)
T2.put(hero=0)
s.dust(lambda f: [(x, 12 + f * 0.5, 0.4) for x in range(-18, 19, 6)] if f % 4 == 1 and f > 8 else [], 2.6, density=0.4)
