"""From above: the front turns round and runs, the back has not heard yet and still pushes on. What does not fit goes over the edge."""

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.road import narrows
from films.spartans.stage.rout import rout, rout_put
from library.armies.herd import ROWS, Herd

s.mark_f(1, (37, -54, 47), (9, -17, 0), 27)
s.mark_f(s.n, (38, -60, 42), (10, -27, 0), 27)
narrows(s, "day", clear=[(-26, 30, -130, 70)], fine=[(12, 30, -60, 14, 0.6)], focus=(40, -24))
S = lambda f: -1.0 - (f - 1) * 0.26
f = F(s)
r = np.random.default_rng(8)
X, Y = ROWS(20, 13, (0, 0), 0, 2.2, 3.0, 0.15)
go = np.array([S(k) for k in range(1, s.n + 2)])[:, None]
L = Herd(s, "Spartan", X, Y + go, 0.0, "charge")
L.mode[:] = np.where((Y < 2) & ((f + np.arange(len(X)) * 7) % 34 < 18), "thrust", "charge")
L.put(hero=0, flag=None)
R = rout(
    s.n,
    S,
    files=17,
    rows=40,
    y0=-4.0,
    late=-18,
    news=0.80,
    fall=0.45,
    north=0.46,
    south=0.50,
    seed=4,
    start=26,
    shove=0.24,
)
rout_put(s, R, hero=40)
