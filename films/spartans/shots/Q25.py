"""In the middle of the closed line, to his men. On 'nothing!' every spear behind him comes down."""

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.common import blur, fr
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from library.people.greeks.kings import arms, leonidas, upright

s.mark_f(1, (3.4, 19.6, 5.4), (0.1, 30, 5.3), 40)
s.mark_f(s.n, (2.6, 21.4, 5.3), (0, 30, 5.6), 43)
narrows(s, "day", clear=[(-26, 26, -30, 120)], fine=[(-24, 24, 14, 44, 0.35)], focus=(50, 30))
A = 17
f = F(s)
r = np.random.default_rng(4)
X, Y = ROWS(20, 9, (0, 34.2))
row = np.arange(180) // 20
t0 = A + r.uniform(-2, 3, 180)
L = Herd(s, "Spartan", X, Y, 0.0, "wall", phase0=r.uniform(0, 0.5, 180))
L.mode[:] = np.where(row == 0, "wall", np.where(f < t0, "wall3", "wall2"))
L.put(hero=26, flag=None)
a = leonidas(s, (0, 30, 0), 0.10, "fierce")
arms(s, a, right=(-1.75, -0.7, 1.0), f=1)
upright(s, a, "spear", (1, (0, -0.05, 1)), (A - 3, (0, -0.10, 1)), (A + 5, (0.02, -1, 0.22)), (s.n, (0.02, -1, 0.20)))
s.gesture(a, (0, 0, 0, 34), (fr(s, 7), 0, 0, 34), (fr(s, 14), -4, 0, 0), (1, 4, 0, -8))
s.spot((0, 30, 6.4), (4, -7, 2), (1, 0.84, 0.66), 340, 3)
blur(s, 2.4)
