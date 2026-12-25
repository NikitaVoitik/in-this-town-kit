"""The crash, from the edge of the road: levelled spears and shields hit the loose line at a run. The first rows fly."""

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.road import narrows
from films.spartans.stage.rout import rout, rout_put
from library.armies.herd import ROWS, Herd

H0 = 8
s.mark_f(1, (35, 3.5, 12.5), (-4, 3.5, 2.6), 27)
s.mark_f(H0, (34, 1.0, 11.0), (-4, 1.6, 2.8), 27)
s.mark_f(s.n, (33, -6.0, 10.0), (-2, -4.2, 2.6), 27)
narrows(s, "day", clear=[(-26, 30, -70, 110)], fine=[(10, 30, -24, 34, 0.5)], focus=(40, -8))
S = lambda f: 9.0 - (f - 1) * 0.50 if f < H0 else 9.0 - (H0 - 1) * 0.50 - (f - H0) * 0.30
f = F(s)
r = np.random.default_rng(11)
X, Y = ROWS(20, 13, (0, 0), 0, 2.2, 3.0, 0.3)
go = np.array([S(k) for k in range(1, s.n + 2)])[:, None]
L = Herd(s, "Spartan", X, Y + go + r.uniform(-0.25, 0.25, len(X)) * 2, 0.0, "charge")
L.mode[:] = np.where((f >= H0) & (Y < 2) & ((f + np.arange(len(X)) * 7) % 30 < 18), "thrust", "charge")
L.put(hero=30, flag=None)
R = rout(s.n, S, rows=26, y0=3.0, late=H0 + 3, news=0.9, fall=0.30, north=0.24, south=0.34, seed=6)
i0 = np.where(R["Y"][H0 - 1] > S(H0) - 9.5)[0]
h = None
_put = Herd.put


def fly(H, *a, **k):
    if H.army == "Roman":
        for _j, i in enumerate(i0):
            if r.random() < 0.80:
                t = H0 + 1 + int((S(H0) - 3 - R["Y"][H0 - 1][i]) * 0.8 + r.uniform(0, 3))
                t = max(H0 + 1, t)
                H.fling(
                    i,
                    t,
                    (r.uniform(-0.10, 0.22), -r.uniform(0.16, 0.40), r.uniform(0.50, 0.95)),
                    (r.uniform(-0.19, -0.09), r.uniform(-0.06, 0.06)),
                    0.058,
                    floor=0.0,
                )
    return _put(H, *a, **k)


Herd.put = fly
rout_put(s, R, hero=34, flags=lambda i: i % 31 == 7 and R["X"][0][i] < -4)
Herd.put = _put
s.dust(
    lambda f: [(x, S(f) - 3, 1) for x in range(-18, 19, 4)] if H0 <= f <= H0 + 10 and f % 3 == 0 else [],
    3.0,
    density=0.45,
)
s.shake(H0, H0 + 16, 0.5)
