"""The turtle: one roof of shields. Three steps, three shoves, and the bronze line slides back."""

from math import pi

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.common import N_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth

s.mark_f(1, (27.0, -13.0, 12.5), (-3.0, 3.5, 1.6), 25)
s.mark_f(s.n, (27.4, -11.5, 12.5), (-3.0, 5.0, 1.6), 25)
narrows(s, "day", clear=[(-26, 26, -120, 70)], fine=[(-24, 24, -34, 24, 0.5)], focus=(50, 0))
f = F(s)
p = np.sum([smooth((f - a) / 6) for a in (4, 15, 33)], 0) * 4.4
r = np.random.default_rng(2)
X, Y = ROWS(20, 12, (0, 0))
L = Herd(s, "Spartan", X, Y + p * (1 - 0.012 * (Y / 3.2)), 0.0, "wall", phase0=r.uniform(0, 0.4, 240))
L.pitch[:] = 0
fx, fy = ROWS(17, 1, (0, -4.6), pi, 2.45)
T1 = Herd(s, "Turtle front", fx, np.tile(fy, (s.n + 1, 1)) + p, N_, "march", phase0=0.0)
st = p / 8.8
T1.phase = np.broadcast_to(st, T1.phase.shape).copy()
fx, fy = ROWS(17, 14, (0, -7.6), pi, 2.45, 2.75)
T2 = Herd(s, "Turtle", fx, np.tile(fy, (s.n + 1, 1)) + p, N_, "march", phase0=0.0)
T2.phase = np.broadcast_to(st, T2.phase.shape).copy()
for h in (L, T1, T2):
    h.put(hero=30)
s.dust(
    lambda f: [(x, -3 + (f // 14) * 3, 0.4) for x in range(-18, 19, 5)] if f in (5, 7, 16, 18, 34, 36) else [],
    2.4,
    density=0.5,
)
for a in (4, 15, 33):
    s.shake(a, a + 6, 0.22, a)
